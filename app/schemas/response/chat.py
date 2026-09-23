# pyrefly: ignore [missing-import]
from pydantic import BaseModel, Field
from typing import List, Optional

class PersonaInfo(BaseModel):
    id: str
    name: str
    avatar: str
    tagline: str
    description: str
    sample_quote: str

class PersonaChatResponse(BaseModel):
    reply: str
    persona: str
    persona_name: str
    timestamp: str

class SMSParseResponse(BaseModel):
    bank_name: Optional[str] = None
    transaction_type: str = "unknown"  # 'expense', 'income', 'unknown'
    amount: Optional[float] = None
    balance_after: Optional[float] = None
    category: Optional[str] = None
    description: Optional[str] = None
    raw_message: Optional[str] = None
