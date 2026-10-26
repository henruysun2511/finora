# pyrefly: ignore [missing-import]
from fastapi import APIRouter, File, UploadFile, HTTPException, Body
from typing import Dict, Any, Optional
from pydantic import BaseModel

from app.services.ocr.ocr_unified_service import ocr_unified_service
from app.services.speech.stt_service import stt_service
from app.services.nlp.nlp_service import nlp_service
from app.services.llm.persona_service import persona_service
from app.services.llm.gemini_svc import GeminiClient
from app.schemas.response.transaction import ExtractedTransactionResponse

router = APIRouter(tags=["Model Gateway"])

class ExtractTransactionPayload(BaseModel):
    text: str
    today: Optional[str] = None

class TextPayload(BaseModel):
    text: str

class CategoryPayload(BaseModel):
    text: str
    type: Optional[str] = None
    candidates: Optional[list] = None

class GeneratePayload(BaseModel):
    mascot: Optional[str] = "nora"
    persona: Optional[str] = "nora"
    action: Optional[str] = None
    prompt: Optional[str] = None
    message: Optional[str] = None
    text: Optional[str] = None
    system_prompt: Optional[str] = None  # Lấy trực tiếp từ database AssetTier của finora_be
    systemPrompt: Optional[str] = None   # Hỗ trợ camelCase từ NestJS
    user_balance: Optional[float] = None
    monthly_budget: Optional[float] = None
    amount: Optional[float] = None
    category: Optional[str] = None
    history: Optional[list] = None

# 1. OCR (Nhận diện chữ trên ảnh hóa đơn)
@router.post("/ocr")
async def ocr_endpoint(file: UploadFile = File(...)):
    """
    Endpoint chuẩn hóa theo yêu cầu finora_be:
    Đọc ảnh hóa đơn -> Trả về text và confidence.
    """
    try:
        image_bytes = await file.read()
        mime_type = file.content_type or "image/jpeg"
        result = await ocr_unified_service.extract_text(image_bytes, mime_type)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR error: {str(e)}")

# 2. STT (Chuyển giọng nói sang văn bản)
@router.post("/stt")
async def stt_endpoint(file: UploadFile = File(...)):
    """
    Endpoint chuẩn hóa theo yêu cầu finora_be:
    Nhận diện giọng nói -> Trả về text transcript.
    """
    try:
        audio_bytes = await file.read()
        mime_type = file.content_type or "audio/mp3"
        result = await stt_service.transcribe(audio_bytes, mime_type)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"STT error: {str(e)}")

# 3. INTENT (Phân loại ý định)
@router.post("/intent")
async def intent_endpoint(payload: TextPayload):
    """
    Endpoint chuẩn hóa theo yêu cầu finora_be:
    Phân loại ý định người dùng (ADD_EXPENSE, ADD_INCOME, TRANSFER, ...).
    """
    try:
        result = await nlp_service.classify_intent(payload.text)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Intent classification error: {str(e)}")

# 4. CATEGORY (Phân loại danh mục chi tiêu)
@router.post("/category")
async def category_endpoint(payload: CategoryPayload):
    """
    Endpoint chuẩn hóa theo yêu cầu finora_be:
    Phân loại danh mục (Ăn uống, Di chuyển, Mua sắm, ...) kèm danh sách candidates nếu có.
    """
    try:
        result = await nlp_service.classify_category(payload.text, payload.candidates)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Category classification error: {str(e)}")

# 5. GENERATE (Sinh lời thoại Mascot)
@router.post("/generate")
async def generate_endpoint(payload: Dict[str, Any] = Body(...)):
    """
    Endpoint chuẩn hóa theo yêu cầu finora_be:
    Sinh lời thoại trợ lý Mascot theo phong cách và bối cảnh tài chính.
    """
    try:
        result = await persona_service.generate_response(payload)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation error: {str(e)}")

# 6. EXTRACT TRANSACTION (Bóc tách giao dịch tự nhiên qua Gemini)
@router.post("/extract-transaction", response_model=ExtractedTransactionResponse)
async def extract_transaction_endpoint(payload: ExtractTransactionPayload):
    """
    Endpoint chuẩn hóa: Bóc tách thông tin giao dịch từ câu nói tự nhiên (chia tiền, ngày, loại, tên, địa điểm, ghi chú).
    """
    try:
        gemini = GeminiClient()
        result = await gemini.extract_transaction(payload.text, payload.today)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Transaction extraction error: {str(e)}")

