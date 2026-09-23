# pyrefly: ignore [missing-import]
from google import genai
# pyrefly: ignore [missing-import]
from google.genai import types
import json

from app.core.config import settings
from app.schemas.response.receipt import ReceiptParseResponse
from app.schemas.response.chat import SMSParseResponse
from app.services.llm.prompts import (
    RECEIPT_PARSING_PROMPT,
    VOICE_RECEIPT_PROMPT,
    PERSONA_PROMPTS,
    SMS_PARSING_PROMPT,
)


class GeminiClient:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )

    async def generate(self, prompt: str):

        response = await self.client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
        )

        return response.text

    async def parse_receipt(self, text: str) -> ReceiptParseResponse:
        prompt = RECEIPT_PARSING_PROMPT.format(text=text)
        response = await self.client.aio.models.generate_content(
            model=settings.gemini_model,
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
        persona: str = "strict_mom",
        custom_system_prompt: str | None = None,
        user_balance: float | None = None,
        monthly_budget: float | None = None,
        history: list | None = None,
    ) -> str:
        base_instruction = PERSONA_PROMPTS.get(persona) or PERSONA_PROMPTS["strict_mom"]
        if persona == "custom" and custom_system_prompt:
            base_instruction = custom_system_prompt

        context_info = []
        if user_balance is not None:
            context_info.append(f"- Số dư tài khoản hiện tại của người dùng: {user_balance:,.0f} VND")
        if monthly_budget is not None:
            context_info.append(f"- Hạn mức ngân sách tháng này: {monthly_budget:,.0f} VND")

        system_instruction = base_instruction
        if context_info:
            system_instruction += "\n\n[BỐI CẢNH TÀI CHÍNH HIỆN TẠI CỦA NGƯỜI DÙNG]:\n" + "\n".join(context_info)
            system_instruction += "\nHãy dựa vào số dư và ngân sách này để phản ứng phù hợp với tính cách của bạn!"

        # Build contents list
        contents = []
        if history:
            for item in history[-8:]:  # Giữ tối đa 8 tin nhắn gần nhất
                role = "user" if getattr(item, "role", "") in ("user", "human") else "model"
                contents.append(
                    types.Content(
                        role=role,
                        parts=[types.Part.from_text(text=getattr(item, "content", ""))]
                    )
                )

        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=message)]
            )
        )

        response = await self.client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.7,
            )
        )

        return response.text or ""

    async def parse_sms(self, text: str) -> SMSParseResponse:
        prompt = SMS_PARSING_PROMPT.format(text=text)
        response = await self.client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=SMSParseResponse,
            )
        )
        parsed = SMSParseResponse.model_validate_json(response.text)
        parsed.raw_message = text
        return parsed