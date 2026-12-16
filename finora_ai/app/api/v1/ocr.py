from fastapi import APIRouter, File, HTTPException, UploadFile

from app.schemas.response.receipt import ReceiptParseResponse
from app.services.ocr.ocr_unified_service import ocr_unified_service

router = APIRouter(
    prefix="/ocr",
    tags=["OCR"],
)


@router.post("/receipt", response_model=ReceiptParseResponse)
async def parse_receipt(file: UploadFile = File(...)):
    """
    Accepts an image file of a receipt, extracts text locally (Local-first PaddleOCR)
    and parses PII-masked text into a structured JSON using Gemini AI.
    """
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File uploaded must be an image.")

    try:
        image_bytes = await file.read()
        if not image_bytes:
            raise HTTPException(status_code=400, detail="Uploaded image file is empty.")
        mime_type = file.content_type or "image/jpeg"

        result = await ocr_unified_service.extract_and_parse_receipt(image_bytes, mime_type)
        receipt = result.get("receipt")
        if not receipt:
            raise HTTPException(
                status_code=503,
                detail="Extracted OCR text but structured JSON parsing is temporarily unavailable.",
            )
        return ReceiptParseResponse.model_validate(receipt)
    except HTTPException:
        raise
    except TimeoutError as e:
        raise HTTPException(status_code=503, detail=f"Receipt OCR timed out: {str(e)}")
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=f"Receipt OCR service unavailable: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing receipt: {str(e)}")
