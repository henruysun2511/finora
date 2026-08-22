# pyrefly: ignore [missing-import]
from google import genai

from app.core.config import settings


class GeminiClient:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )

    async def generate(self, prompt: str):

        response = await self.client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

        return response.text