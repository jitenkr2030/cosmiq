from pydantic import BaseModel, validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class ChatSessionBase(BaseModel):
    title: str


class ChatSessionCreate(ChatSessionBase):
    pass


class ChatSessionResponse(ChatSessionBase):
    id: int
    user_id: int
    chart_id: Optional[int] = None
    context_data: Dict[str, Any]
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


class ChatMessageBase(BaseModel):
    content: str


class ChatMessageCreate(ChatMessageBase):
    pass


class ChatMessageResponse(ChatMessageBase):
    id: int
    session_id: int
    role: str
    metadata: Dict[str, Any]
    created_at: str
    
    class Config:
        from_attributes = True


class ChatHistory(BaseModel):
    session_id: int
    messages: List[ChatMessageResponse]