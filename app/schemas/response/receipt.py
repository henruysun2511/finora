# pyrefly: ignore [missing-import]
from pydantic import BaseModel
from typing import List

class ReceiptItem(BaseModel):
    name: str | None
    quantity: float | None
    unit_price: float | None
    total: float | None

class ReceiptParseResponse(BaseModel):
    merchant_name: str | None
    merchant_address: str | None
    customer_name: str | None
    items: List[ReceiptItem]
    subtotal: float | None
    tax: float | None
    total_amount: float | None
    currency: str | None = None
    date: str | None = None
    tip: float | None = None
    bank_name: str | None = None
    bank_account_name: str | None = None
    bank_account_number: str | None = None