# pyrefly: ignore [missing-import]
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class ChatMessage(BaseModel):
    role: str = Field(description="Role: 'user' or 'assistant' or 'model'")
    content: str = Field(description="Message content")

class PersonaChatRequest(BaseModel):
    message: str = Field(..., description="User message to the assistant")
    persona: str = Field(default="strict_mom", description="Key of persona: strict_mom, sarcastic_friend, financial_expert, gentle_coach, custom")
    custom_system_prompt: Optional[str] = Field(None, description="Custom system prompt if persona is 'custom'")
    user_balance: Optional[float] = Field(None, description="Current user balance in VND")
    monthly_budget: Optional[float] = Field(None, description="User monthly budget in VND")
    history: Optional[List[ChatMessage]] = Field(default_factory=list, description="Recent conversation history")

class SMSParseRequest(BaseModel):
    text: str = Field(..., description="Raw SMS bank notification text")
