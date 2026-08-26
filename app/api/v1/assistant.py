# pyrefly: ignore [missing-import]
from fastapi import APIRouter

from app.services.llm.gemini_svc import GeminiClient


router = APIRouter(
    prefix="/assistant",
    tags=["Assistant"],
)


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