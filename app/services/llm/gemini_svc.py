# pyrefly: ignore [missing-import]
from google import genai
# pyrefly: ignore [missing-import]
from google.genai import types
import json

from app.core.config import settings
from app.schemas.response.receipt import ReceiptParseResponse
from app.services.llm.prompts import RECEIPT_PARSING_PROMPT, VOICE_RECEIPT_PROMPT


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
            model=settings.gemini_model,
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