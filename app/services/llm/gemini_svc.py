from google import genai
from google.genai import types

from app.core.config import settings
from app.schemas.response.receipt import ReceiptParseResponse
from app.schemas.response.chat import SMSParseResponse
from app.schemas.response.transaction import ExtractedTransactionResponse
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
            "gemini-3.5-flash-lite",
            "gemini-3.1-flash-lite",
            "gemini-2.5-flash-lite",
            "gemini-2.5-flash",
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
        response = await self.client.aio.models.generate_content(
            model=settings.gemini_voice_model,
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
        response = await self.client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
        )
        return (response.text or "").strip()

    async def transcribe_audio(self, audio_bytes: bytes, mime_type: str = "audio/mp3") -> str:
        prompt = "Hãy nghe và chuyển đoạn âm thanh tiếng Việt này thành văn bản chính xác nhất. Chỉ trả về nội dung câu nói bằng tiếng Việt, không kèm định dạng markdown hay giải thích."
        response = await self.client.aio.models.generate_content(
            model=settings.gemini_voice_model,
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

