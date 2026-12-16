# pyrefly: ignore [missing-import]
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import settings
from app.schemas.response.receipt import ReceiptParseResponse
from app.services.llm.gemini_svc import gemini_client
from app.services.speech.stt_service import stt_service

router = APIRouter(
    prefix="/voice",
    tags=["Voice"],
)


@router.post("/receipt", response_model=ReceiptParseResponse)
async def parse_voice_receipt(file: UploadFile = File(...)):
    """
    Accepts an audio file of a user speaking their expenses and parses it into a structured JSON receipt.
    In Local-first privacy mode (default), transcribes locally via Faster-Whisper/PhoWhisper first
    and only sends PII-masked text to Gemini for JSON structuring.
    """
    if file.content_type and not file.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="File uploaded must be an audio file.")

    try:
        audio_bytes = await file.read()
        if not audio_bytes:
            raise HTTPException(status_code=400, detail="Uploaded audio file is empty.")
        mime_type = file.content_type or "audio/mp3"

        if settings.strict_local_media_privacy or (settings.stt_primary or "local").lower() == "local":
            stt_res = await stt_service.transcribe(audio_bytes, mime_type)
            transcript = (stt_res.get("text") or "").strip()
            if not transcript:
                raise HTTPException(status_code=422, detail="Could not transcribe speech from audio.")
            return await gemini_client.parse_receipt(transcript)

        return await gemini_client.parse_voice_receipt(audio_bytes, mime_type)
    except HTTPException:
        raise
    except TimeoutError as e:
        raise HTTPException(status_code=503, detail=f"Voice receipt timed out: {str(e)}")
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=f"Voice receipt service unavailable: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing voice receipt: {str(e)}")
