# pyrefly: ignore [missing-import]
import re
from typing import Any, List, Optional
from pydantic import BaseModel, Field, field_validator


def _coerce_optional_float(value: Any) -> Optional[float]:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.strip()
        # Strip currency symbols and spaces
        cleaned = re.sub(r"(?i)(?:vnd|vnđ|đ|usd|\$|\s)", "", cleaned)
        if not cleaned:
            return None
        # Handle Vietnamese thousands separator like "200.000" or "1.250.000"
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", cleaned):
            cleaned = cleaned.replace(".", "")
        elif re.fullmatch(r"\d{1,3}(?:,\d{3})+", cleaned):
            cleaned = cleaned.replace(",", "")
        else:
            cleaned = cleaned.replace(",", ".")
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


class ReceiptItem(BaseModel):
    name: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    total: Optional[float] = None

    @field_validator("quantity", "unit_price", "total", mode="before")
    @classmethod
    def _parse_float_fields(cls, v: Any) -> Optional[float]:
        return _coerce_optional_float(v)


class ReceiptParseResponse(BaseModel):
    merchant_name: Optional[str] = None
    merchant_address: Optional[str] = None
    customer_name: Optional[str] = None
    items: List[ReceiptItem] = Field(default_factory=list)
    subtotal: Optional[float] = None
    tax: Optional[float] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = None
    date: Optional[str] = None
    tip: Optional[float] = None
    bank_name: Optional[str] = None
    bank_account_name: Optional[str] = None
    bank_account_number: Optional[str] = None

    @field_validator("subtotal", "tax", "total_amount", "tip", mode="before")
    @classmethod
    def _parse_float_fields(cls, v: Any) -> Optional[float]:
        return _coerce_optional_float(v)

    @field_validator("items", mode="before")
    @classmethod
    def _default_items(cls, v: Any) -> Any:
        return [] if v is None else v
