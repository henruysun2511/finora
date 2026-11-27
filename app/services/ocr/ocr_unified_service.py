# pyrefly: ignore [missing-import]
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
        1. Ưu tiên PaddleOCR nếu có sẵn trên máy.
        2. Fallback sang Gemini 1.5 Flash Vision nếu PaddleOCR chưa cài hoặc lỗi.
        """
        # 1. Thử PaddleOCR
        if paddle_svc.is_available:
            try:
                text = paddle_svc.process_image(image_bytes)
                if text and len(text.strip()) > 5:
                    lines = [line.strip() for line in text.split('\n') if line.strip()]
                    return {
                        "text": text,
                        "lines": lines,
                        "confidence": 0.93,
                        "engine": "paddleocr"
                    }
            except Exception as e:
                logger.warning(f"PaddleOCR processing failed, falling back to Gemini: {e}")

        # 2. Fallback Gemini Vision
        try:
            text = await self.gemini.extract_text_from_image(image_bytes, mime_type)
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            return {
                "text": text,
                "lines": lines,
                "confidence": 0.96,
                "engine": "gemini-vision"
            }
        except Exception as e:
            logger.error(f"OCR extraction failed completely: {e}")
            raise e

ocr_unified_service = OCRUnifiedService()
