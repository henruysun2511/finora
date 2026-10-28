from fastapi import APIRouter, File, UploadFile, HTTPException

from app.services.ocr.ocr_unified_service import ocr_unified_service
from app.services.llm.gemini_svc import GeminiClient
from app.schemas.response.receipt import ReceiptParseResponse

router = APIRouter(
    prefix="/ocr",
    tags=["OCR"],
)

@router.post("/receipt", response_model=ReceiptParseResponse)
async def parse_receipt(file: UploadFile = File(...)):
    """
    Accepts an image file of a receipt, extracts text using unified OCR (PaddleOCR + Gemini Vision fallback),
    and parses it into a structured JSON using Gemini AI.
    """
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File uploaded must be an image.")

    try:
        # Read image bytes
        image_bytes = await file.read()
        mime_type = file.content_type or "image/jpeg"
        
        # 1. OCR processing with unified service (local fallback to vision)
        ocr_res = await ocr_unified_service.extract_text(image_bytes, mime_type)
        ocr_text = ocr_res.get("text", "").strip()
        
        if not ocr_text:
            raise HTTPException(status_code=400, detail="Could not extract any text from the image.")

        # 2. Parse text with Gemini
        client = GeminiClient()
        receipt_data = await client.parse_receipt(ocr_text)
        
        return receipt_data
        
    except Exception as e:
        # For simplicity, returning error string directly. In prod, use logging.
        raise HTTPException(status_code=500, detail=f"Error parsing receipt: {str(e)}")
