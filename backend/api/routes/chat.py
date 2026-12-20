from fastapi import APIRouter, HTTPException, Depends
from typing import List
from controllers.chat_controller import ChatController
from dtos.chat_dto import (
    ChatSessionResponse,
    ChatSessionListItem,
    CreateSessionRequest,
    SendMessageRequest,
    SendMessageResponse,
    CreateSessionWithMessageResponse
)
from middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.get("/sessions", response_model=List[ChatSessionListItem])
async def get_sessions(current_user: dict = Depends(get_current_user)):
    """Get all chat sessions for the current user."""
    user_id = current_user.get("id") or current_user.get("_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")
    
    return ChatController.get_user_sessions(str(user_id))

@router.post("/sessions", response_model=ChatSessionListItem)
async def create_session(
    request: CreateSessionRequest = None,
    current_user: dict = Depends(get_current_user)
):
    """Create a new chat session."""
    user_id = current_user.get("id") or current_user.get("_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")
    
    title = request.title if request else "New Chat"
    return ChatController.create_session(str(user_id), title)

@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a specific chat session with all messages."""
    user_id = current_user.get("id") or current_user.get("_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")
    
    session = ChatController.get_session(session_id, str(user_id))
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return session

@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a chat session."""
    user_id = current_user.get("id") or current_user.get("_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")
    
    deleted = ChatController.delete_session(session_id, str(user_id))
    if not deleted:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {"message": "Session deleted successfully"}

@router.post("/sessions/{session_id}/messages", response_model=SendMessageResponse)
async def send_message(
    session_id: str,
    request: SendMessageRequest,
    current_user: dict = Depends(get_current_user)
):
    """Send a message to a chat session and get AI response."""
    user_id = current_user.get("id") or current_user.get("_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")
    
    if not request.content or not request.content.strip():
        raise HTTPException(status_code=400, detail="Message content is required")
    
    result = ChatController.send_message(session_id, str(user_id), request.content.strip())
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return result

@router.post("/sessions/new-message", response_model=CreateSessionWithMessageResponse)
async def create_session_with_message(
    request: SendMessageRequest,
    current_user: dict = Depends(get_current_user)
):
    """Create a new session and send the first message in one operation."""
    user_id = current_user.get("id") or current_user.get("_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")
    
    if not request.content or not request.content.strip():
        raise HTTPException(status_code=400, detail="Message content is required")
    
    return ChatController.create_session_with_message(str(user_id), request.content.strip())

