from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from .recipe import RecipeResponse

class MessageBase(BaseModel):
    """Base message DTO."""
    role: str  # 'user' or 'assistant'
    content: str

class MessageResponse(MessageBase):
    """Response DTO for a message."""
    id: str
    recipes: Optional[List[RecipeResponse]] = None
    created_at: datetime

class ChatSessionResponse(BaseModel):
    """Full chat session response with messages."""
    id: str
    user_id: str
    title: str
    messages: List[MessageResponse]
    created_at: datetime
    updated_at: datetime

class ChatSessionListItem(BaseModel):
    """Summary item for session list in sidebar."""
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int

class CreateSessionRequest(BaseModel):
    """Request to create a new chat session."""
    title: Optional[str] = "New Chat"

class SendMessageRequest(BaseModel):
    """Request to send a message in a session."""
    content: str

class SendMessageResponse(BaseModel):
    """Response after sending a message."""
    user_message: MessageResponse
    assistant_message: MessageResponse

class CreateSessionWithMessageResponse(BaseModel):
    """Response after creating a new session with initial message."""
    session: ChatSessionListItem
    user_message: MessageResponse
    assistant_message: MessageResponse

