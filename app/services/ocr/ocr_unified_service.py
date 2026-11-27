# pyrefly: ignore [missing-import]
import asyncio
import logging
from typing import Dict, Any, List
from app.services.ocr.paddle_service import ocr_service as paddle_svc
from app.services.llm.gemini_svc import gemini_client

logger = logging.getLogger("OCRUnifiedService")

class OCRUnifiedService:
    @property
    def gemini(self):
        return gemini_client

    async def extract_text(self, image_bytes: bytes, mime_type: str = "image/jpeg") -> Dict[str, Any]:
        """
        Đọc ảnh hóa đơn tiếng Việt:
        1. Ưu tiên Gemini Vision (nhanh ~2-4s và chính xác dấu tiếng Việt trên CPU).
        2. Fallback sang PaddleOCR local nếu Gemini lỗi hoặc hết quota.
        """
        # 1. Ưu tiên Gemini Vision
        try:
            text = await self.gemini.extract_text_from_image(image_bytes, mime_type)
            if text and len(text.strip()) > 5:
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                return {
                    "text": text,
                    "lines": lines,
                    "confidence": 0.96,
                    "engine": "gemini-vision"
                }
        except Exception as e:
            logger.warning(f"Gemini Vision OCR failed, falling back to PaddleOCR: {e}")

        # 2. Fallback PaddleOCR (chạy trong thread pool để không block event loop)
        if paddle_svc.is_available:
            try:
                text = await asyncio.to_thread(paddle_svc.process_image, image_bytes)
                if text and len(text.strip()) > 5:
                    lines = [line.strip() for line in text.split('\n') if line.strip()]
                    return {
                        "text": text,
                        "lines": lines,
                        "confidence": 0.93,
                        "engine": "paddleocr"
                    }
            except Exception as e:
                logger.error(f"PaddleOCR fallback failed: {e}")
                raise e

        raise RuntimeError("OCR extraction failed: no OCR engine produced valid text")

ocr_unified_service = OCRUnifiedService()
