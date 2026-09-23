# pyrefly: ignore [missing-import]
from fastapi import APIRouter, HTTPException
from datetime import datetime
from typing import List

from app.services.llm.gemini_svc import GeminiClient
from app.schemas.request.chat import PersonaChatRequest, SMSParseRequest
from app.schemas.response.chat import (
    PersonaInfo,
    PersonaChatResponse,
    SMSParseResponse,
)

router = APIRouter(
    prefix="/assistant",
    tags=["Assistant"],
)

PERSONAS_METADATA = [
    PersonaInfo(
        id="strict_mom",
        name="Mẹ Nghiêm Khắc",
        avatar="👵",
        tagline="Tiết kiệm là quốc sách! Đừng để mẹ thấy con mua linh tinh.",
        description="Phong cách mẹ Việt Nam truyền thống, xót tiền, hay cằn nhằn khi bạn tiêu xài hoang phí nhưng luôn thương con.",
        sample_quote="Trời đất ơi! Lại trà sữa với mua sắm linh tinh, định ăn không khí qua ngày hả con?"
    ),
    PersonaInfo(
        id="sarcastic_friend",
        name="Bạn Thân GenZ",
        avatar="💅",
        tagline="Cà khịa không trượt phát nào! Ví tiền đang khóc thét kìa.",
        description="Phong cách GenZ xéo xắc, đanh đá, dùng từ lóng cực hài hước, châm chọc thói quen săn sale và mua sắm bốc đồng.",
        sample_quote="Ủa alo đại gia? Tài khoản còn 30k mà order ly trà sữa 70k full topping hả bồ tèo?"
    ),
    PersonaInfo(
        id="financial_expert",
        name="Chuyên Gia Tài Chính",
        avatar="📈",
        tagline="Logic, định lượng & Kỷ luật. Tối ưu hóa dòng tiền và tương lai.",
        description="Cố vấn tài chính chuyên nghiệp (CFA/Wall Street), phân tích nguyên tắc 50/30/20, quỹ dự phòng và chi phí cơ hội.",
        sample_quote="Khoản chi này đang chiếm 18% ngân sách tuần. Bạn có muốn chuyển sang danh mục chi tiêu không thiết yếu?"
    ),
    PersonaInfo(
        id="gentle_coach",
        name="Coach Dịu Dàng",
        avatar="🌱",
        tagline="Lắng nghe & Chữa lành. Đừng tự trách mình, chúng ta cùng làm lại.",
        description="Huấn luyện viên tài chính tâm lý, đồng cảm lúc căng thẳng chi tiêu, khích lệ và xây dựng thói quen nhỏ tích cực.",
        sample_quote="Mình hiểu hôm nay bạn đã rất áp lực. Đừng quá dằn vặt, ngày mai chúng ta bắt đầu lại từng bước nhỏ nhé."
    ),
    PersonaInfo(
        id="custom",
        name="Tự Tùy Biến (Custom)",
        avatar="🎭",
        tagline="Tự do sáng tạo nhân vật theo trí tưởng tượng của bạn.",
        description="Cho phép bạn nhập System Prompt riêng để AI hóa thân thành bất kỳ nhân vật nào bạn muốn.",
        sample_quote="Xin chào! Tôi sẽ nói chuyện theo đúng kịch bản và tính cách bạn thiết lập."
    )
]

@router.get("/personas", response_model=List[PersonaInfo])
async def get_personas():
    """Trả về danh sách các persona tính cách có sẵn."""
    return PERSONAS_METADATA

@router.post("/chat", response_model=PersonaChatResponse)
async def chat_with_persona(req: PersonaChatRequest):
    """
    Chat với trợ lý tài chính AI theo tính cách (Persona),
    tự động lồng ghép số dư tài khoản và hạn mức ngân sách của người dùng.
    """
    try:
        client = GeminiClient()
        reply = await client.chat_persona(
            message=req.message,
            persona=req.persona,
            custom_system_prompt=req.custom_system_prompt,
            user_balance=req.user_balance,
            monthly_budget=req.monthly_budget,
            history=req.history,
        )

        persona_name = next(
            (p.name for p in PERSONAS_METADATA if p.id == req.persona),
            req.persona
        )

        return PersonaChatResponse(
            reply=reply,
            persona=req.persona,
            persona_name=persona_name,
            timestamp=datetime.now().strftime("%H:%M:%S")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi phản hồi Persona AI: {str(e)}")

@router.post("/parse-sms", response_model=SMSParseResponse)
async def parse_sms_notification(req: SMSParseRequest):
    """
    Bóc tách tin nhắn SMS biến động số dư ngân hàng thành JSON có cấu trúc.
    """
    try:
        client = GeminiClient()
        parsed = await client.parse_sms(req.text)
        return parsed
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi phân tích SMS: {str(e)}")

@router.post("/test")
async def test_ai():
    client = GeminiClient()
    result = await client.generate(
        "Bạn là trợ lý quản lý chi tiêu. "
        "Hãy nói một câu chào ngắn bằng tiếng Việt."
    )
    return {
        "response": result
    }