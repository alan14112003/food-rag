from pydantic import Field, BaseModel
from typing import List, Optional
from datetime import datetime

class MessageInDB(BaseModel):
    """Message stored in database as part of a chat session."""
    id: str
    role: str  # 'user' or 'assistant'
    content: str
    recipes: Optional[List[dict]] = None  # Recipe data for assistant messages
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ChatSessionInDB(BaseModel):
    """Chat session model for database storage."""
    id: str = Field(..., alias="_id")
    user_id: str
    title: str = "New Chat"
    messages: List[MessageInDB] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
