from google import genai
from google.genai import types

from app.core.config import settings
from app.schemas.response.receipt import ReceiptParseResponse
from app.schemas.response.chat import SMSParseResponse
from app.schemas.response.transaction import ExtractedTransactionResponse
from app.schemas.response.query_plan import QueryPlanResponse
from app.services.llm.prompts import (
    RECEIPT_PARSING_PROMPT,
    VOICE_RECEIPT_PROMPT,
    PERSONA_PROMPTS,
    SMS_PARSING_PROMPT,
    TRANSACTION_EXTRACTION_PROMPT,
)


class GeminiClient:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )

    async def _generate_with_failover(
        self,
        contents,
        config=None,
        preferred_model: str | None = None,
    ):
        import logging
        logger = logging.getLogger("gemini_failover")
        models_to_try = [
            preferred_model or settings.gemini_model,
            "gemini-3.8-flash",
            "gemini-3.7-flash",
            "gemini-3.5-flash",
            "gemini-3.5-flash-lite",
            "gemini-3.1-flash-lite",
        ]
        unique_models = []
        for m in models_to_try:
            if m and m not in unique_models:
                unique_models.append(m)

        last_err = None
        for model_name in unique_models:
            try:
                response = await self.client.aio.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config,
                )
                return response
            except Exception as e:
                logger.warning(f"Model {model_name} failed: {e}. Trying fallback...")
                last_err = e
                continue
        raise last_err

    async def generate(self, prompt: str):
        response = await self._generate_with_failover(contents=prompt)
        return response.text

    async def parse_receipt(self, text: str) -> ReceiptParseResponse:
        prompt = RECEIPT_PARSING_PROMPT.format(text=text)
        response = await self._generate_with_failover(
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ReceiptParseResponse,
            )
        )
        return ReceiptParseResponse.model_validate_json(response.text)

    async def parse_voice_receipt(self, audio_bytes: bytes, mime_type: str) -> ReceiptParseResponse:
        response = await self._generate_with_failover(
            preferred_model=settings.gemini_voice_model,
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
                VOICE_RECEIPT_PROMPT
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ReceiptParseResponse,
            )
        )
        return ReceiptParseResponse.model_validate_json(response.text)

    async def chat_persona(
        self,
        message: str,
        persona: str = "nora",
        custom_system_prompt: str | None = None,
        user_balance: float | None = None,
        monthly_budget: float | None = None,
        monthly_spent: float | None = None,
        total_debt: float | None = None,
        net_worth: float | None = None,
        history: list | None = None,
    ) -> str:
        # 1. Ưu tiên số 1: systemPrompt lấy trực tiếp từ database AssetTier của backend
        if custom_system_prompt and custom_system_prompt.strip():
            base_instruction = custom_system_prompt.strip()
        else:
            # 2. Fallback dự phòng nếu backend không truyền systemPrompt
            base_instruction = PERSONA_PROMPTS.get(persona) or PERSONA_PROMPTS.get("nora") or ""

        context_info = []
        if user_balance is not None:
            context_info.append(f"- Số dư ví khả dụng hiện tại: {user_balance:,.0f} VND")
        if net_worth is not None and net_worth != user_balance:
            context_info.append(f"- Tổng tài sản ròng (Net Worth): {net_worth:,.0f} VND")
        if total_debt is not None and total_debt > 0:
            context_info.append(f"- Tổng dư nợ đang vay: {total_debt:,.0f} VND (Cần lưu ý kiểm soát trả nợ!)")
        if monthly_spent is not None:
            context_info.append(f"- Tổng chi tiêu trong tháng này: {monthly_spent:,.0f} VND")
        if monthly_budget is not None and monthly_budget > 0:
            context_info.append(f"- Hạn mức ngân sách tháng này: {monthly_budget:,.0f} VND")
            if monthly_spent is not None:
                pct = (monthly_spent / monthly_budget) * 100
                context_info.append(f"- Tiến độ ngân sách: Đã sử dụng {pct:.1f}%")
                if pct >= 100:
                    context_info.append("- Trạng thái ngân sách: ĐÃ VƯỢT TRẦN (Cảnh báo đỏ!)")
                elif pct >= 80:
                    context_info.append("- Trạng thái ngân sách: SẮP VƯỢT TRẦN (Cảnh báo vàng)")

        system_instruction = base_instruction
        if context_info:
            system_instruction += "\n\n[BỐI CẢNH TÀI CHÍNH THỰC TẾ CỦA NGƯỜI DÙNG]:\n" + "\n".join(context_info)
            system_instruction += (
                "\n\n[HƯỚNG DẪN PHẢN HỒI THEO BỐI CẢNH]:\n"
                "- Khi trò chuyện, chào hỏi hoặc đưa ra lời khuyên (chitchat/advice), hãy LUÔN ĐỂ MẮT và linh hoạt lồng ghép khéo léo bối cảnh số dư, ngân sách thực tế này của người dùng theo đúng tính cách của bạn (ví dụ: nhắc nhở thắt lưng buộc bụng nếu ngân sách cạn/đang nợ; hoặc khích lệ, gợi ý mục tiêu tích lũy nếu số dư dồi dào).\n"
                "- Tuyệt đối không đưa ra lời khuyên chung chung xa rời thực tế ví tiền của người dùng."
            )

        # Build contents list với quy tắc nghiêm ngặt của Gemini:
        # 1. Luân phiên luồng thoại: user -> model -> user -> model -> ... -> user (tin cuối cùng)
        # 2. Không được có 2 lượt cùng role liên tiếp
        # 3. Lượt bắt đầu phải là user
        # 4. Hỗ trợ an toàn cả dict lẫn Pydantic object
        raw_turns = []
        if history:
            for item in history[-10:]:
                if isinstance(item, dict):
                    role_val = item.get("role") or ""
                    text_val = item.get("content") or item.get("text") or ""
                else:
                    role_val = getattr(item, "role", "")
                    text_val = getattr(item, "content", "") or getattr(item, "text", "")
                
                text_clean = str(text_val or "").strip()
                if not text_clean:
                    continue
                role_norm = "user" if str(role_val).lower() in ("user", "human") else "model"
                raw_turns.append((role_norm, text_clean))

        # Thêm tin nhắn hiện tại của người dùng vào cuối
        current_user_text = str(message or "").strip()
        raw_turns.append(("user", current_user_text))

        # Chuẩn hóa luân phiên: gộp các lượt liên tiếp cùng role
        merged_turns = []
        for role, text in raw_turns:
            if not text:
                continue
            if merged_turns and merged_turns[-1][0] == role:
                merged_turns[-1] = (role, f"{merged_turns[-1][1]}\n{text}")
            else:
                merged_turns.append((role, text))

        # Đảm bảo lượt đầu tiên bắt đầu bằng "user"
        while merged_turns and merged_turns[0][0] != "user":
            merged_turns.pop(0)

        contents = [
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=text)]
            )
            for role, text in merged_turns
        ]

        if not contents:
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=current_user_text or "Xin chào!")]
                )
            ]

        response = await self._generate_with_failover(
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.7,
            ),
        )

        return response.text or ""

    async def parse_sms(self, text: str) -> SMSParseResponse:
        prompt = SMS_PARSING_PROMPT.format(text=text)
        response = await self._generate_with_failover(
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=SMSParseResponse,
            ),
        )
        parsed = SMSParseResponse.model_validate_json(response.text)
        parsed.raw_message = text
        return parsed

    async def extract_text_from_image(self, image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
        prompt = "Hãy đọc và trích xuất toàn bộ chữ trên hình ảnh này thành văn bản tiếng Việt chính xác theo thứ tự từ trên xuống dưới. Chỉ trả về nội dung chữ được đọc từ ảnh, không thêm lời chào hay giải thích."
        response = await self._generate_with_failover(
            preferred_model=settings.gemini_model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
        )
        return (response.text or "").strip()

    async def transcribe_audio(self, audio_bytes: bytes, mime_type: str = "audio/mp3") -> str:
        prompt = "Hãy nghe và chuyển đoạn âm thanh tiếng Việt này thành văn bản chính xác nhất. Chỉ trả về nội dung câu nói bằng tiếng Việt, không kèm định dạng markdown hay giải thích."
        response = await self._generate_with_failover(
            preferred_model=settings.gemini_voice_model,
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
                prompt,
            ],
        )
        return (response.text or "").strip()

    async def extract_transaction(self, text: str, today: str | None = None) -> ExtractedTransactionResponse:
        from datetime import datetime, timedelta
        now = datetime.now()
        today_str = today or now.strftime("%Y-%m-%d")
        yesterday_str = (now - timedelta(days=1)).strftime("%Y-%m-%d")
        day_before_str = (now - timedelta(days=2)).strftime("%Y-%m-%d")

        prompt = TRANSACTION_EXTRACTION_PROMPT.format(
            text=text,
            today=today_str,
            yesterday=yesterday_str,
            day_before=day_before_str,
        )

        response = await self._generate_with_failover(
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ExtractedTransactionResponse,
            ),
        )

        return ExtractedTransactionResponse.model_validate_json(response.text)

    async def plan_financial_query(
        self,
        text: str,
        categories: list | None = None,
        today: str | None = None,
    ) -> QueryPlanResponse:
        cats_str = ", ".join([c if isinstance(c, str) else c.get("name", "") for c in (categories or []) if c]) or "Ăn uống, Di chuyển, Mua sắm, Hóa đơn & Tiện ích, Giải trí, Sức khỏe, Giáo dục"
        prompt = f"""Bạn là bộ điều phối truy vấn tài chính (Query Planner / Function Calling Agent) cho trợ lý tài chính cá nhân FINORA.
Nhiệm vụ: Phân tích ngữ nghĩa câu hỏi tự nhiên của người dùng và chọn chính xác 1 trong 10 hàm nghiệp vụ đã được phê duyệt cùng các tham số cần thiết.

Danh sách 10 hàm nghiệp vụ (Function Definitions):
1. 'get_debt_summary': Người dùng hỏi về nợ, số nợ, tiền nợ, các khoản nợ, đi vay, cho vay, ai nợ mình, mình nợ ai, nợ quá hạn, trả nợ (Ví dụ: "số nợ tháng này bao nhiêu", "ai đang nợ tôi", "tôi nợ bao nhiêu", "nợ nần thế nào").
2. 'get_wallet_balances': Người dùng hỏi về số dư ví, tài khoản ngân hàng còn bao nhiêu tiền, tiền trong ví còn lại, kiểm tra số dư hiện tại (Ví dụ: "ví còn bao nhiêu tiền", "số dư hiện tại", "tài khoản còn tiền không").
3. 'get_budget_health': Người dùng hỏi về ngân sách, hạn mức chi tiêu, tình hình ngân sách, có bị bội chi không, tốc độ tiêu tiền mỗi ngày (burn rate), dự báo bao giờ hết tiền.
4. 'get_rule_50_30_20': Người dùng hỏi về quy tắc 50/30/20, cơ cấu chi tiêu thiết yếu (50%) - hưởng thụ (30%) - tích lũy (20%), cân đối tài chính.
5. 'get_spending_habits': Người dùng hỏi về thói quen chi tiêu, hay tiêu tiền vào thứ mấy trong tuần, khung giờ nào tiêu nhiều nhất (sáng/trưa/tối/đêm), heatmap chi tiêu.
6. 'get_cashflow_savings': Người dùng hỏi về dòng tiền ròng (thu trừ chi), tháng này để dành / tiết kiệm được bao nhiêu, tỷ lệ tiết kiệm (savings rate).
7. 'compare_periods': Người dùng so sánh chi tiêu giữa 2 kỳ (tháng này so với tháng trước, tuần này so với tuần trước, chi tiêu tăng hay giảm bao nhiêu).
8. 'get_recent_transactions': Người dùng muốn xem/liệt kê danh sách các giao dịch gần đây, vừa chi những gì, lịch sử giao dịch mới nhất.
9. 'get_top_categories': Người dùng hỏi về TOP chi tiêu, danh mục nào tốn tiền nhất, khoản nào chi nhiều nhất, top 3/top 5 tiêu tốn nhất.
10. 'get_spending_summary': Người dùng hỏi tổng chi tiêu, tổng thu nhập, cơ cấu chi tiêu chung trong kỳ (hôm nay, tuần này, tháng này), hoặc hỏi chi riêng cho 1 danh mục cụ thể (vd: "tháng này chi bao nhiêu tiền ăn", "tiền cà phê tuần này").

Quy tắc bóc tách tham số:
- time_range: TODAY (hôm nay), YESTERDAY (hôm qua), THIS_WEEK (tuần này), LAST_WEEK (tuần trước), THIS_MONTH (tháng này), LAST_MONTH (tháng trước). Mặc định 'THIS_MONTH' nếu người dùng không nói rõ thời gian.
- category_name: Tên danh mục người dùng hỏi riêng (nếu có, đối chiếu với: {cats_str}).
- limit: Số lượng số nguyên (nếu có nói top 3, top 5, 10 giao dịch gần đây).
- direct_question: Tóm tắt thật ngắn gọn câu hỏi cụ thể của người dùng để trả lời đúng trọng tâm.

Câu hỏi của người dùng: "{text}"
Mốc thời gian hôm nay: {today or "hôm nay"}
"""
        response = await self._generate_with_failover(
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=QueryPlanResponse,
            ),
        )
        return QueryPlanResponse.model_validate_json(response.text)

