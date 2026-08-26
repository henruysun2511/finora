# pyrefly: ignore [missing-import]
from fastapi import APIRouter, File, UploadFile, HTTPException
from app.services.llm.gemini_svc import GeminiClient
from app.schemas.response.receipt import ReceiptParseResponse

router = APIRouter(
    prefix="/voice",
    tags=["Voice"],
)

@router.post("/receipt", response_model=ReceiptParseResponse)
async def parse_voice_receipt(file: UploadFile = File(...)):
    """
    Accepts an audio file of a user speaking their expenses,
    and parses it into a structured JSON receipt using Gemini Audio capability.
    """
    if file.content_type and not file.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="File uploaded must be an audio file.")
        
    try:
        audio_bytes = await file.read()
        mime_type = file.content_type or "audio/mp3"
        
        client = GeminiClient()
        receipt_data = await client.parse_voice_receipt(audio_bytes, mime_type)
        
        return receipt_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing voice receipt: {str(e)}")
