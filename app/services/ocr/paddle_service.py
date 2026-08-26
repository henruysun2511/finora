import numpy as np
# pyrefly: ignore [missing-import]
import cv2
# pyrefly: ignore [missing-import]
from paddleocr import PaddleOCR
from app.services.ocr.parser import OCRParser

class PaddleOCRService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(PaddleOCRService, cls).__new__(cls)
            # Initialize PaddleOCR on first usage
            # use_angle_cls=True helps with rotated images from Android
            cls._instance.ocr = PaddleOCR(lang='vi', use_angle_cls=True, device="gpu:0")
        return cls._instance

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
