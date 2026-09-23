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

    @property
    def ocr(self):
        if self._ocr is None:
            # Lazy import to avoid protobuf conflict on app startup
            from paddleocr import PaddleOCR
            self._ocr = PaddleOCR(lang='vi', use_angle_cls=True, device="gpu:0")
        return self._ocr


    def process_image(self, image_bytes: bytes) -> str:
        """
        Processes an image from bytes, runs OCR, and returns the extracted text.
        
        Args:
            image_bytes: The raw bytes of the image sent from the client.
            
        Returns:
            str: The parsed OCR text.
        """
        # Decode the image bytes into a numpy array for paddleocr
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise ValueError("Could not decode image from bytes")

        # Run OCR
        result = self.ocr.ocr(img, cls=True)
        
        # Parse the result
        return OCRParser.parse(result)

# Create a default instance to be imported and used across the app
ocr_service = PaddleOCRService()
