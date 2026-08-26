# pyrefly: ignore [missing-import]
from fastapi import APIRouter, File, UploadFile, HTTPException
# pyrefly: ignore [missing-import]
from fastapi.responses import JSONResponse

from app.services.ocr.paddle_service import ocr_service
from app.services.llm.gemini_svc import GeminiClient
from app.schemas.response.receipt import ReceiptParseResponse

router = APIRouter(
    prefix="/ocr",
    tags=["OCR"],
)

@router.post("/receipt", response_model=ReceiptParseResponse)
async def parse_receipt(file: UploadFile = File(...)):
    """
    Accepts an image file of a receipt, extracts text using PaddleOCR,
    and parses it into a structured JSON using Gemini AI.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File uploaded must be an image.")

    try:
        # Read image bytes
        image_bytes = await file.read()
        
        # 1. OCR processing
        ocr_text = ocr_service.process_image(image_bytes)
        
        if not ocr_text:
            raise HTTPException(status_code=400, detail="Could not extract any text from the image.")

        # 2. Parse text with Gemini
        client = GeminiClient()
        receipt_data = await client.parse_receipt(ocr_text)
        
        return receipt_data
        
    except Exception as e:
        # For simplicity, returning error string directly. In prod, use logging.
        raise HTTPException(status_code=500, detail=f"Error parsing receipt: {str(e)}")
