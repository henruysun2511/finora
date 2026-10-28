import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.api.v1.router import api_router
from app.api.v1.model_gateway import router as model_gateway_router

app = FastAPI(
    title="AI Expense Service",
    description="AI microservice for expense management (OCR, Voice, Persona Chat)",
    version="0.2.0",
)

# Cấu hình CORS để Web Dashboard và Mobile App có thể gọi API thuận lợi
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
        "message": "Dashboard UI is preparing. Visit /docs for Swagger API."
    }

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "ai-expense-service",
        "version": "0.2.0",
        "features": ["ocr_receipt", "voice_receipt", "persona_chat", "sms_parser"]
    }