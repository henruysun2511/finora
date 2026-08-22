# pyrefly: ignore [missing-import]
from fastapi import FastAPI

app = FastAPI(
    title = "API AI Quản Lý Tài Chính",
    version="1.0.0"
) 

@app.get("/")
async def root():
    return {
        "message": "Chào mừng đến với API AI Quản Lý Tài Chính"
    }