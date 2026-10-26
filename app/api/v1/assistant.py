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
        id="ash",
        name="Ash - Kẻ Sinh Tồn",
        avatar="🕸️",
        tagline="Nợ nần áp lực lắm! Thắt lưng buộc bụng tuyệt đối để trả nợ.",
        description="Đại diện Net Worth < 0. Cẩn trọng thái quá, hoảng loạn trước các khoản chi không thiết yếu, ưu tiên số 1 là sinh tồn và trả nợ.",
        sample_quote="Khoan đã!! Ly trà sữa này bằng cả 3 bữa mì tôm của chúng ta đấy! Bỏ xuống, bỏ xuống ngay!"
    ),
    PersonaInfo(
        id="penny",
        name="Penny - Kế Toán Săn Sale",
        avatar="🐷",
        tagline="Tích tiểu thành đại! Đếm từng đồng lẻ, săn sale tối ưu từng nghìn.",
        description="Đại diện 0 - 1 Triệu VND. Tỉ mỉ, chi li, nữ hoàng săn voucher freeship, nâng niu heo đất và ám ảnh việc tích luỹ từng đồng xu lẻ.",
        sample_quote="Đợi đã bạn iu ơi! Nếu áp mã giảm giá này vào thứ 6 thì rẻ hơn được 15k! Đừng mua vội nha!"
    ),
    PersonaInfo(
        id="sage",
        name="Sage - Người Làm Vườn",
        avatar="🌱",
        tagline="Chậm mà chắc. Tưới nước cho mầm cây tài chính và giữ kỷ luật mỗi ngày.",
        description="Đại diện 1M - 5 Triệu VND. Ấm áp, kiên nhẫn, coi tài chính như cái cây cần tưới nước, cân bằng giữa tiết kiệm và tự thưởng nhỏ.",
        sample_quote="Quỹ dự phòng của chúng ta đang nhú mầm rất đẹp rồi. Chậm mà chắc, hôm nay bạn tiêu xài rất có kỷ luật đấy."
    ),
    PersonaInfo(
        id="nora",
        name="Nora - HLV Đời Sống",
        avatar="⚡",
        tagline="Mascot chính của Finora. Cân bằng giữa tận hưởng cuộc sống và kỷ luật 50/30/20.",
        description="Đại diện 5M - 20 Triệu VND. Điềm tĩnh, logic, chuyên nghiệp, đưa ra lời khuyên dựa trên dữ liệu phân tích và ngân sách.",
        sample_quote="Khoản chi 500k này vẫn nằm trong quỹ Giải trí của tháng. Bạn hoàn toàn có thể chi trả mà không ảnh hưởng mục tiêu chung."
    ),
    PersonaInfo(
        id="jade",
        name="Jade - Chiến Lược Gia",
        avatar="📈",
        tagline="Tiền không được nằm yên! Dùng tiền đẻ ra tiền và dùng tiền mua lại thời gian.",
        description="Đại diện 20M - 100 Triệu VND. Sắc sảo, thực tế, ghét tiền nhàn rỗi nằm im một chỗ, khuyến khích đầu tư sinh lời và mua lại thời gian.",
        sample_quote="Số tiền này để không trong thẻ ATM làm gì? Chuyển ngay 10 triệu vào quỹ tích lũy sinh lời đi."
    ),
    PersonaInfo(
        id="ruby",
        name="Ruby - Quý Cô Hưởng Thụ",
        avatar="👑",
        tagline="Đời quá ngắn để dùng đồ rẻ tiền! Quẹt thẻ mua hẳn đồ Auth đi cưng.",
        description="Đại diện 100M - 500 Triệu VND. Sang chảnh, tinh tế, trải nghiệm thượng lưu cao cấp, cổ vũ mua sắm xứng tầm đẳng cấp.",
        sample_quote="Đừng mua cái túi fake đó nữa. Quẹt thẻ mua hẳn đồ Auth đi cưng, bạn dư sức mà! 💳"
    ),
    PersonaInfo(
        id="bellingham",
        name="Bellingham - Chủ Tịch",
        avatar="🎩",
        tagline="Tiền lẻ không quan trọng, đa dạng hóa danh mục đầu tư và thâu tóm tài sản mới là chân ái!",
        description="Đại diện 500M+ VND. Tư duy tỷ phú, vĩ mô, bỏ qua phân tích chi tiêu lặt vặt, tập trung gom tài sản lớn và đầu tư mạo hiểm.",
        sample_quote="Ly cà phê 100k? Thích thì mua luôn cái chuỗi cà phê đó đi, cấn trừ vào quỹ đầu tư mạo hiểm. 🎩"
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