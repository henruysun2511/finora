import asyncio
import os
import sys

# Ensure the app root is in the path so imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.ocr.paddle_service import ocr_service
from app.services.llm.gemini_svc import GeminiClient
from dotenv import load_dotenv

load_dotenv()

async def main():
    image_path = os.path.join(os.path.dirname(__file__), "images", "canva-hoá-đơn-kinh-doanh-thực-phẩm-xanh-lá-đơn-sắc-t-6Q-ZUnWNY.jpg")
    print(f"Loading image from {image_path}")
    
    with open(image_path, "rb") as f:
        image_bytes = f.read()
    
    print("Running OCR...")
    ocr_text = ocr_service.process_image(image_bytes)
    
    print("\n--- OCR Text Extracted ---")
    print(ocr_text)
    print("--------------------------\n")
    
    print("Running LLM Parsing...")
    client = GeminiClient()
    receipt_data = await client.parse_receipt(ocr_text)
    
    print("\n--- LLM JSON Response ---")
    print(receipt_data.model_dump_json(indent=2))
    print("-------------------------")

if __name__ == "__main__":
    asyncio.run(main())
