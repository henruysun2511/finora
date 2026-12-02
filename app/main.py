import asyncio
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.model_gateway import router as model_gateway_router
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.observability import ObservabilityMiddleware, setup_logging
from app.services.llm.gemini_svc import gemini_client
from app.services.ocr.ocr_unified_service import ocr_unified_service
from app.services.ocr.paddle_service import ocr_service as paddle_svc
from app.services.speech.stt_service import stt_service

logger = logging.getLogger("finora_ai.main")


async def _warmup_local_models() -> None:
    """Preloads local CPU models in the background at startup to prevent cold-start timeouts."""
    if settings.preload_local_stt and settings.enable_local_stt:
        try:
            ok = await asyncio.to_thread(stt_service.warmup)
            logger.info("Background warmup local STT: %s", "ready" if ok else "skipped/unavailable")
        except Exception as e:
            logger.warning("Background warmup local STT error: %s", e)

    if settings.preload_paddle_ocr and paddle_svc.is_available:
        try:
            ok = await asyncio.to_thread(paddle_svc.warmup)
            logger.info("Background warmup PaddleOCR: %s", "ready" if ok else "skipped/unavailable")
        except Exception as e:
            logger.warning("Background warmup PaddleOCR error: %s", e)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging()
    logger.info(
        "Starting AI Expense Service (strict_local_media_privacy=%s, stt_primary=%s, ocr_primary=%s, gemini_model=%s)",
        settings.strict_local_media_privacy,
        settings.stt_primary,
        settings.ocr_primary,
        settings.gemini_model,
    )
    warmup_task = asyncio.create_task(_warmup_local_models())
    try:
        yield
    finally:
        if not warmup_task.done():
            warmup_task.cancel()


app = FastAPI(
    title="AI Expense Service",
    description="AI microservice for expense management (Local-first OCR, Voice STT, Privacy-safe Gemini JSON, Persona Chat)",
    version="0.3.0",
    lifespan=lifespan,
)

# Cấu hình CORS để Web Dashboard và Mobile App có thể gọi API thuận lợi
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(ObservabilityMiddleware)

# Router API v1
app.include_router(
    api_router,
    prefix="/api/v1",
)
# Đồng thời mount trực tiếp ở root để tương thích với finora_be ModelGatewayService (/ocr, /stt, /intent, /category, /generate)
app.include_router(model_gateway_router)

# Mount thư mục static nếu tồn tại
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
@app.get("/test")
async def serve_test_ui():
    """Giao diện Dashboard thử nghiệm toàn diện các tính năng AI."""
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {
        "status": "ok",
        "service": "ai-expense-service",
        "message": "Dashboard UI is preparing. Visit /docs for Swagger API.",
    }


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "ai-expense-service",
        "version": "0.3.0",
        "features": ["ocr_receipt", "voice_receipt", "persona_chat", "sms_parser"],
        "privacy": {
            "strict_local_media_privacy": settings.strict_local_media_privacy,
            "stt_primary": settings.stt_primary,
            "ocr_primary": settings.ocr_primary,
        },
    }


@app.get("/health/ready")
async def health_ready():
    """Readiness probe exposing actual model load status and engine circuit breakers."""
    return {
        "status": "ready" if (gemini_client.is_configured or stt_service.is_local_loaded or paddle_svc.is_loaded) else "degraded",
        "privacy": {
            "strict_local_media_privacy": settings.strict_local_media_privacy,
            "stt_primary": settings.stt_primary,
            "ocr_primary": settings.ocr_primary,
        },
        "engines": {
            "gemini": {
                "configured": gemini_client.is_configured,
                "primary_model": settings.gemini_model,
                "fallback_models": settings.fallback_model_list,
                "disable_thinking": settings.gemini_disable_thinking,
                "circuit": gemini_client.circuit.status(),
            },
            "local_stt": {
                "enabled": settings.enable_local_stt,
                "configured_model": settings.local_stt_model,
                "loaded_model": getattr(stt_service, "_loaded_model_name", None),
                "loaded": stt_service.is_local_loaded,
                "circuit": stt_service.local_circuit.status(),
            },
            "paddle_ocr": {
                "installed": paddle_svc.is_available,
                "loaded": paddle_svc.is_loaded,
                "circuit": ocr_unified_service.paddle_circuit.status(),
            },
        },
    }
