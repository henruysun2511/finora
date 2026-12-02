# pyrefly: ignore [missing-import]
import asyncio
import logging
from typing import Any, Dict, Optional

from app.core.config import settings
from app.core.resilience import EngineCircuitBreaker, TTLCache
from app.schemas.response.receipt import ReceiptParseResponse
from app.services.llm.gemini_svc import gemini_client
from app.services.ocr.image_preprocess import optimize_receipt_image
from app.services.ocr.paddle_service import ocr_service as paddle_svc

logger = logging.getLogger("OCRUnifiedService")


def _receipt_to_summary_text(receipt: ReceiptParseResponse) -> str:
    parts = []
    if receipt.merchant_name:
        parts.append(receipt.merchant_name)
    if receipt.date:
        parts.append(f"Ngày: {receipt.date}")
    for item in receipt.items or []:
        if item.name:
            price = f" {item.total:,.0f}" if item.total is not None else ""
            qty = f" x{item.quantity:g}" if item.quantity else ""
            parts.append(f"{item.name}{qty}{price}")
    if receipt.total_amount is not None:
        parts.append(f"Tổng cộng: {receipt.total_amount:,.0f}")
    return "\n".join(parts).strip()


class OCRUnifiedService:
    def __init__(self):
        self._cache = TTLCache(
            max_size=settings.cache_max_size,
            ttl_seconds=settings.cache_ttl_seconds,
        )
        self.paddle_circuit = EngineCircuitBreaker(
            name="paddle_ocr",
            failure_threshold=settings.circuit_failure_threshold,
            cooldown_seconds=settings.circuit_cooldown_seconds,
        )

    @property
    def gemini(self):
        return gemini_client

    @property
    def allow_cloud_media(self) -> bool:
        """Raw image bytes may only be sent to Gemini Vision when strict privacy is disabled."""
        return not settings.strict_local_media_privacy

    async def _run_paddle_ocr(self, opt_bytes: bytes) -> Dict[str, Any]:
        if not paddle_svc.is_available:
            raise RuntimeError("PaddleOCR is not installed or available")
        if self.paddle_circuit.is_open():
            raise RuntimeError("PaddleOCR circuit breaker is temporarily open")

        try:
            text, confidence = await asyncio.wait_for(
                asyncio.to_thread(paddle_svc.process_image_with_confidence, opt_bytes),
                timeout=settings.paddle_ocr_timeout_s,
            )
            if text and len(text.strip()) > 5:
                self.paddle_circuit.record_success()
                lines = [line.strip() for line in text.split("\n") if line.strip()]
                return {
                    "text": text,
                    "lines": lines,
                    "confidence": confidence,
                    "engine": "paddleocr",
                }
            raise RuntimeError("PaddleOCR produced empty or too-short text")
        except Exception as e:
            self.paddle_circuit.record_failure(e)
            raise

    async def _run_gemini_vision_ocr(self, opt_bytes: bytes, mime_type: str) -> Dict[str, Any]:
        text = await self.gemini.extract_text_from_image(opt_bytes, mime_type)
        if text and len(text.strip()) > 5:
            lines = [line.strip() for line in text.split("\n") if line.strip()]
            return {
                "text": text,
                "lines": lines,
                "confidence": 0.96,
                "engine": "gemini-vision",
            }
        raise RuntimeError("Gemini Vision OCR produced empty or too-short text")

    async def extract_text(
        self,
        image_bytes: bytes,
        mime_type: str = "image/jpeg",
    ) -> Dict[str, Any]:
        """
        Đọc ảnh hóa đơn tiếng Việt theo chính sách Local-first bảo mật:
        - Mặc định (OCR_PRIMARY=local): chạy PaddleOCR local để ảnh gốc không rời khỏi server.
        - Khi STRICT_LOCAL_MEDIA_PRIVACY=true: tuyệt đối không gửi raw image lên Gemini Vision.
        - Khi STRICT_LOCAL_MEDIA_PRIVACY=false: cho phép fallback sang Gemini Vision (hoặc ưu tiên
          Gemini Vision nếu OCR_PRIMARY=gemini).
        """
        cache_key = TTLCache.hash_bytes("ocr_text", image_bytes)
        cached = self._cache.get(cache_key)
        if cached is not None:
            return dict(cached)

        opt_bytes, opt_mime = await asyncio.to_thread(
            optimize_receipt_image,
            image_bytes,
            settings.ocr_max_image_dim,
            settings.ocr_jpeg_quality,
        )

        prefer_cloud = (
            (settings.ocr_primary or "local").strip().lower() == "gemini"
            and self.allow_cloud_media
        )
        errors = []

        if prefer_cloud:
            try:
                res = await self._run_gemini_vision_ocr(opt_bytes, opt_mime)
                self._cache.set(cache_key, res)
                return dict(res)
            except Exception as e:
                logger.warning("Gemini Vision OCR failed, falling back to PaddleOCR: %s", e)
                errors.append(f"gemini-vision: {e}")

            try:
                res = await self._run_paddle_ocr(opt_bytes)
                self._cache.set(cache_key, res)
                return dict(res)
            except Exception as e:
                logger.error("PaddleOCR fallback failed: %s", e)
                errors.append(f"paddleocr: {e}")
        else:
            # Local-first path
            try:
                res = await self._run_paddle_ocr(opt_bytes)
                self._cache.set(cache_key, res)
                return dict(res)
            except Exception as e:
                logger.warning("Local PaddleOCR failed: %s", e)
                errors.append(f"paddleocr: {e}")

            if self.allow_cloud_media:
                try:
                    res = await self._run_gemini_vision_ocr(opt_bytes, opt_mime)
                    self._cache.set(cache_key, res)
                    return dict(res)
                except Exception as e:
                    logger.error("Gemini Vision OCR fallback failed: %s", e)
                    errors.append(f"gemini-vision: {e}")

        raise RuntimeError(f"OCR extraction failed ({'; '.join(errors) or 'no engine available'})")

    async def extract_and_parse_receipt(
        self,
        image_bytes: bytes,
        mime_type: str = "image/jpeg",
    ) -> Dict[str, Any]:
        """
        Gộp OCR + xuất JSON hóa đơn chuẩn trong 1 lượt gọi HTTP từ backend:
        - Local-first (mặc định): PaddleOCR local -> mask_pii(text) -> Gemini parse_receipt (chỉ gửi text đã che PII).
        - Cloud Vision (chỉ khi OCR_PRIMARY=gemini & STRICT_LOCAL_MEDIA_PRIVACY=false): 1 lượt Gemini Vision -> JSON.
        """
        cache_key = TTLCache.hash_bytes("ocr_receipt", image_bytes)
        cached = self._cache.get(cache_key)
        if cached is not None:
            return dict(cached)

        opt_bytes, opt_mime = await asyncio.to_thread(
            optimize_receipt_image,
            image_bytes,
            settings.ocr_max_image_dim,
            settings.ocr_jpeg_quality,
        )

        prefer_cloud = (
            (settings.ocr_primary or "local").strip().lower() == "gemini"
            and self.allow_cloud_media
        )

        if prefer_cloud:
            try:
                receipt = await self.gemini.parse_receipt_image(opt_bytes, opt_mime)
                summary_text = _receipt_to_summary_text(receipt)
                lines = [line.strip() for line in summary_text.split("\n") if line.strip()]
                res = {
                    "text": summary_text,
                    "lines": lines,
                    "confidence": 0.96,
                    "engine": "gemini-vision-json",
                    "receipt": receipt.model_dump(),
                }
                self._cache.set(cache_key, res)
                return dict(res)
            except Exception as e:
                logger.warning("Single-pass Gemini Vision receipt failed, falling back to local OCR: %s", e)

        # Local-first: extract text locally, then parse masked text with Gemini JSON
        ocr_res = await self.extract_text(image_bytes, mime_type)
        receipt_dict: Optional[Dict[str, Any]] = None
        try:
            receipt_obj = await self.gemini.parse_receipt(ocr_res["text"])
            receipt_dict = receipt_obj.model_dump()
        except Exception as e:
            logger.warning("Gemini receipt JSON parsing failed after OCR (returning raw OCR text): %s", e)

        res = {
            **ocr_res,
            "receipt": receipt_dict,
        }
        if receipt_dict is not None:
            self._cache.set(cache_key, res)
        return dict(res)


ocr_unified_service = OCRUnifiedService()
