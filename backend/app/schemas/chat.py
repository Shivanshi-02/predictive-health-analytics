from typing import Dict, List, Optional
from pydantic import BaseModel


class ChatContext(BaseModel):
    last_prediction: Optional[Dict] = None
    user_role: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
    context: Optional[ChatContext] = None


class ChatResponse(BaseModel):
    summary: str
    recommendations: List[str]
    warning: str
    suggested_followups: List[str]

