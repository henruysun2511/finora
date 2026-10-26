# pyrefly: ignore [missing-import]
from fastapi import APIRouter

from app.api.v1.assistant import router as assistant_router
from app.api.v1.ocr import router as ocr_router
from app.api.v1.voice import router as voice_router
from app.api.v1.model_gateway import router as model_gateway_router

api_router = APIRouter()

api_router.include_router(assistant_router)
api_router.include_router(ocr_router)
api_router.include_router(voice_router)
api_router.include_router(model_gateway_router)