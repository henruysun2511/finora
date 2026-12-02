# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Body, File, Form, HTTPException, UploadFile
from typing import Dict, Any, Optional
from pydantic import BaseModel

from app.services.ocr.ocr_unified_service import ocr_unified_service
from app.services.speech.stt_service import stt_service
from app.services.nlp.nlp_service import nlp_service
from app.services.llm.persona_service import persona_service
from app.services.llm.gemini_svc import gemini_client
from app.schemas.response.transaction import (
    ExtractedTransactionResponse,
    ExtractedTransactionsResponse,
)
from app.schemas.response.receipt import ReceiptParseResponse
from app.schemas.response.query_plan import QueryPlanResponse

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

# 1. OCR (Nhận diện chữ trên ảnh hóa đơn; hỗ trợ parse_receipt=true để xuất luôn JSON chuẩn trong 1 lượt gọi)
@router.post("/ocr")
async def ocr_endpoint(
    file: UploadFile = File(...),
    parse_receipt: bool = Form(default=False),
):
    """
    Endpoint chuẩn hóa theo yêu cầu finora_be:
    Đọc ảnh hóa đơn (Local-first PaddleOCR) -> Trả về text, confidence,
    và tùy chọn kèm JSON hóa đơn chuẩn (receipt) đã che PII khi parse_receipt=true.
    """
    try:
        image_bytes = await file.read()
        if not image_bytes:
            raise HTTPException(status_code=400, detail="Empty image file")
        mime_type = file.content_type or "image/jpeg"
        if parse_receipt:
            return await ocr_unified_service.extract_and_parse_receipt(image_bytes, mime_type)
        return await ocr_unified_service.extract_text(image_bytes, mime_type)
    except HTTPException:
        raise
    except (TimeoutError, RuntimeError) as e:
        raise HTTPException(status_code=503, detail=f"OCR temporarily unavailable: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR error: {str(e)}")

# 2. STT (Chuyển giọng nói sang văn bản)
@router.post("/stt")
async def stt_endpoint(file: UploadFile = File(...)):
    """
    Endpoint chuẩn hóa theo yêu cầu finora_be:
    Nhận diện giọng nói (Local-first Faster-Whisper/PhoWhisper) -> Trả về text transcript.
    """
    try:
        audio_bytes = await file.read()
        if not audio_bytes:
            raise HTTPException(status_code=400, detail="Empty audio file")
        mime_type = file.content_type or "audio/mp3"
        result = await stt_service.transcribe(audio_bytes, mime_type)
        return result
    except HTTPException:
        raise
    except (TimeoutError, RuntimeError) as e:
        raise HTTPException(status_code=503, detail=f"STT temporarily unavailable: {str(e)}")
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
        local_tx = nlp_service.extract_transaction_local(payload.text, payload.today)
        if local_tx:
            return ExtractedTransactionResponse(**local_tx)
        result = await gemini_client.extract_transaction(payload.text, payload.today)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Transaction extraction error: {str(e)}")


# 6b. EXTRACT MULTIPLE TRANSACTIONS (Bóc tách nhiều giao dịch từ 1 câu nói/tin nhắn)
@router.post("/extract-transactions", response_model=ExtractedTransactionsResponse)
async def extract_transactions_endpoint(payload: ExtractTransactionPayload):
    """
    Endpoint bóc tách danh sách nhiều giao dịch từ một câu nói/tin nhắn dài.
    """
    try:
        local_tx = nlp_service.extract_transaction_local(payload.text, payload.today)
        if local_tx:
            return ExtractedTransactionsResponse(
                transactions=[ExtractedTransactionResponse(**local_tx)]
            )
        return await gemini_client.extract_transactions(payload.text, payload.today)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Multi-transaction extraction error: {str(e)}")

class ExtractReceiptPayload(BaseModel):
    text: str
    today: Optional[str] = None

# 7. EXTRACT RECEIPT (Bóc tách chi tiết hóa đơn từ văn bản OCR qua Gemini)
@router.post("/extract-receipt", response_model=ReceiptParseResponse)
async def extract_receipt_endpoint(payload: ExtractReceiptPayload):
    """
    Endpoint chuẩn hóa: Bóc tách hóa đơn từ văn bản OCR (Gemini AI),
    trả về merchant_name, total_amount, tax, tip, date, items chi tiết.
    """
    try:
        result = await gemini_client.parse_receipt(payload.text)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Receipt extraction error: {str(e)}")

class PlanQueryPayload(BaseModel):
    text: str
    categories: Optional[list] = None
    today: Optional[str] = None

# 8. PLAN QUERY (Agentic Tool Calling / Function Calling cho truy vấn tài chính)
@router.post("/plan-query", response_model=QueryPlanResponse)
async def plan_query_endpoint(payload: PlanQueryPayload):
    """
    Endpoint Agentic Function Calling:
    Gemini đọc hiểu ngữ nghĩa câu hỏi tài chính tiếng Việt,
    chọn chính xác 1 trong 10 hàm nghiệp vụ được phê duyệt cùng tham số.
    """
    try:
        result = await gemini_client.plan_financial_query(
            text=payload.text,
            categories=payload.categories,
            today=payload.today
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query planning error: {str(e)}")


class UnifiedNLURequest(BaseModel):
    text: str
    categories: Optional[list] = None
    today: Optional[str] = None


# 9. UNIFIED NLU (Gộp Intent + Extract Transaction + Category theo kiến trúc Hybrid Local-first)
@router.post("/nlu/analyze")
async def unified_nlu_endpoint(payload: UnifiedNLURequest):
    """
    Endpoint hợp nhất: Ưu tiên xử lý local (0ms, không gửi cloud),
    chỉ fallback 1 lần gọi Gemini (đã che PII) khi câu phức tạp.
    """
    try:
        return await nlp_service.analyze_unified(
            text=payload.text,
            categories=payload.categories,
            today=payload.today,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unified NLU error: {str(e)}")


