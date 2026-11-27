import os
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"

import numpy as np
# pyrefly: ignore [missing-import]
import cv2
from app.services.ocr.parser import OCRParser

class PaddleOCRService:
    _instance = None

    def __init__(self):
        self._ocr = None
        self._available = None

    @property
    def is_available(self) -> bool:
        if self._available is None:
            try:
                import paddleocr
                self._available = True
            except ImportError:
                self._available = False
        return self._available

    @property
    def ocr(self):
        if self._ocr is None:
            # Lazy import to avoid protobuf conflict on app startup
            from paddleocr import PaddleOCR
            try:
                import torch
                use_gpu = torch.cuda.is_available()
            except Exception:
                use_gpu = False
            device = "gpu:0" if use_gpu else "cpu"
            self._ocr = PaddleOCR(lang='vi', use_angle_cls=True, device=device)
        return self._ocr

    def process_image(self, image_bytes: bytes) -> str:
        """
        Processes an image from bytes, runs OCR, and returns the extracted text.
        """
        if not self.is_available:
            raise RuntimeError("PaddleOCR is not installed or available.")

        # Decode the image bytes into a numpy array for paddleocr
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise ValueError("Could not decode image from bytes")

        # Giảm kích thước ảnh quá lớn để tăng tốc độ OCR trên CPU mà vẫn giữ độ nét chữ
        max_dim = 1280
        h, w = img.shape[:2]
        if max(h, w) > max_dim:
            scale = max_dim / float(max(h, w))
            img = cv2.resize(
                img,
                (int(w * scale), int(h * scale)),
                interpolation=cv2.INTER_AREA,
            )

        # Run OCR
        result = self.ocr.ocr(img, cls=True)
        
        # Parse the result
        return OCRParser.parse(result)

# Create a default instance to be imported and used across the app
ocr_service = PaddleOCRService()
