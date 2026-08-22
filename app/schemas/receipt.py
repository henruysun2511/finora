# pyrefly: ignore [missing-import]
from pydantic import BaseModel

class ReceiptParseRequest(BaseModel):
    text: str

class ReceiptParseResponse(BaseModel):
    merchant_name: str|None
    amount: float
    currency: str
    category: str
    description: str
    