# pyrefly: ignore [missing-import]
from fastapi import FastAPI

from app.api.v1.router import api_router

app = FastAPI(
    title="AI Expense Service",
    description="AI microservice for expense management",
    version="0.1.0",
)
app.include_router(
    api_router,
    prefix="/api/v1",
)

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "ai-expense-service",
    }