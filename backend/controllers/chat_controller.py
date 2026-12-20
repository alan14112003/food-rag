from core.db import db
from services.rag_service import RAGService
from dtos.chat_dto import (
    ChatSessionResponse, 
    ChatSessionListItem, 
    MessageResponse,
    SendMessageResponse,
    CreateSessionWithMessageResponse
)
from dtos.recipe import RecipeResponse
from typing import List, Optional
from datetime import datetime
from bson import ObjectId
import uuid

class ChatController:
    """Controller for chat session operations."""
    
    @staticmethod
    def get_user_sessions(user_id: str) -> List[ChatSessionListItem]:
        """Get all chat sessions for a user, ordered by updated_at desc."""
        collection = db.get_collection("chat_sessions")
        cursor = collection.find(
            {"user_id": user_id}
        ).sort("updated_at", -1)
        
        sessions = []
        for doc in cursor:
            sessions.append(ChatSessionListItem(
                id=str(doc["_id"]),
                title=doc.get("title", "New Chat"),
                created_at=doc.get("created_at", datetime.utcnow()),
                updated_at=doc.get("updated_at", datetime.utcnow()),
                message_count=len(doc.get("messages", []))
            ))
        return sessions
    
    @staticmethod
    def get_session(session_id: str, user_id: str) -> Optional[ChatSessionResponse]:
        """Get a single session with all messages."""
        collection = db.get_collection("chat_sessions")
        
        try:
            doc = collection.find_one({
                "_id": ObjectId(session_id),
                "user_id": user_id
            })
        except:
            return None
            
        if not doc:
            return None
            
        messages = []
        for msg in doc.get("messages", []):
            recipes = None
            if msg.get("recipes"):
                recipes = [
                    RecipeResponse(
                        id=r.get("id", ""),
                        title=r.get("title", ""),
                        ingredients=r.get("ingredients", ""),
                        instructions=r.get("instructions", ""),
                        image_name=r.get("image_name", "")
                    ) for r in msg["recipes"]
                ]
            messages.append(MessageResponse(
                id=msg.get("id", ""),
                role=msg.get("role", "user"),
                content=msg.get("content", ""),
                recipes=recipes,
                created_at=msg.get("created_at", datetime.utcnow())
            ))
            
        return ChatSessionResponse(
            id=str(doc["_id"]),
            user_id=doc["user_id"],
            title=doc.get("title", "New Chat"),
            messages=messages,
            created_at=doc.get("created_at", datetime.utcnow()),
            updated_at=doc.get("updated_at", datetime.utcnow())
        )
    
    @staticmethod
    def create_session(user_id: str, title: str = "New Chat") -> ChatSessionListItem:
        """Create a new chat session."""
        collection = db.get_collection("chat_sessions")
        
        now = datetime.utcnow()
        doc = {
            "user_id": user_id,
            "title": title,
            "messages": [],
            "created_at": now,
            "updated_at": now
        }
        
        result = collection.insert_one(doc)
        
        return ChatSessionListItem(
            id=str(result.inserted_id),
            title=title,
            created_at=now,
            updated_at=now,
            message_count=0
        )
    
    @staticmethod
    def delete_session(session_id: str, user_id: str) -> bool:
        """Delete a chat session."""
        collection = db.get_collection("chat_sessions")
        
        try:
            result = collection.delete_one({
                "_id": ObjectId(session_id),
                "user_id": user_id
            })
            return result.deleted_count > 0
        except:
            return False
    
    @staticmethod
    def send_message(session_id: str, user_id: str, content: str) -> Optional[SendMessageResponse]:
        """Send a message to a session and get AI response."""
        collection = db.get_collection("chat_sessions")
        
        # Verify session belongs to user
        try:
            session = collection.find_one({
                "_id": ObjectId(session_id),
                "user_id": user_id
            })
        except:
            return None
            
        if not session:
            return None
        
        now = datetime.utcnow()
        
        # Create user message
        user_message = {
            "id": str(uuid.uuid4()),
            "role": "user",
            "content": content,
            "recipes": None,
            "created_at": now
        }
        
        # Get AI response using RAG service
        rag = RAGService.get_instance()
        ai_result = rag.get_recipe_suggestions_natural(content, top_k=12)
        
        # Create assistant message
        assistant_message = {
            "id": str(uuid.uuid4()),
            "role": "assistant",
            "content": ai_result.get("llm_response", ""),
            "recipes": ai_result.get("recipes", []),
            "created_at": datetime.utcnow()
        }
        
        # Update session title if it's the first message
        update_data = {
            "$push": {
                "messages": {
                    "$each": [user_message, assistant_message]
                }
            },
            "$set": {
                "updated_at": datetime.utcnow()
            }
        }
        
        # Update title from first user message if session is new
        if len(session.get("messages", [])) == 0:
            # Use first ~50 chars of message as title
            title = content[:50] + "..." if len(content) > 50 else content
            update_data["$set"]["title"] = title
        
        collection.update_one(
            {"_id": ObjectId(session_id)},
            update_data
        )
        
        # Build response
        user_msg_response = MessageResponse(
            id=user_message["id"],
            role="user",
            content=content,
            recipes=None,
            created_at=user_message["created_at"]
        )
        
        assistant_recipes = None
        if assistant_message["recipes"]:
            assistant_recipes = [
                RecipeResponse(
                    id=r.get("id", ""),
                    title=r.get("title", ""),
                    ingredients=r.get("ingredients", ""),
                    instructions=r.get("instructions", ""),
                    image_name=r.get("image_name", "")
                ) for r in assistant_message["recipes"]
            ]
        
        assistant_msg_response = MessageResponse(
            id=assistant_message["id"],
            role="assistant",
            content=assistant_message["content"],
            recipes=assistant_recipes,
            created_at=assistant_message["created_at"]
        )
        
        return SendMessageResponse(
            user_message=user_msg_response,
            assistant_message=assistant_msg_response
        )
    
    @staticmethod
    def create_session_with_message(user_id: str, content: str) -> CreateSessionWithMessageResponse:
        """Create a new session and send the first message in one operation."""
        collection = db.get_collection("chat_sessions")
        
        now = datetime.utcnow()
        
        # Use first ~50 chars of message as title
        title = content[:50] + "..." if len(content) > 50 else content
        
        # Create user message
        user_message = {
            "id": str(uuid.uuid4()),
            "role": "user",
            "content": content,
            "recipes": None,
            "created_at": now
        }
        
        # Get AI response using RAG service
        rag = RAGService.get_instance()
        ai_result = rag.get_recipe_suggestions_natural(content, top_k=12)
        
        # Create assistant message
        assistant_message = {
            "id": str(uuid.uuid4()),
            "role": "assistant",
            "content": ai_result.get("llm_response", ""),
            "recipes": ai_result.get("recipes", []),
            "created_at": datetime.utcnow()
        }
        
        # Create session with messages
        doc = {
            "user_id": user_id,
            "title": title,
            "messages": [user_message, assistant_message],
            "created_at": now,
            "updated_at": datetime.utcnow()
        }
        
        result = collection.insert_one(doc)
        session_id = str(result.inserted_id)
        
        # Build session response
        session = ChatSessionListItem(
            id=session_id,
            title=title,
            created_at=now,
            updated_at=doc["updated_at"],
            message_count=2
        )
        
        # Build message responses
        user_msg_response = MessageResponse(
            id=user_message["id"],
            role="user",
            content=content,
            recipes=None,
            created_at=user_message["created_at"]
        )
        
        assistant_recipes = None
        if assistant_message["recipes"]:
            assistant_recipes = [
                RecipeResponse(
                    id=r.get("id", ""),
                    title=r.get("title", ""),
                    ingredients=r.get("ingredients", ""),
                    instructions=r.get("instructions", ""),
                    image_name=r.get("image_name", "")
                ) for r in assistant_message["recipes"]
            ]
        
        assistant_msg_response = MessageResponse(
            id=assistant_message["id"],
            role="assistant",
            content=assistant_message["content"],
            recipes=assistant_recipes,
            created_at=assistant_message["created_at"]
        )
        
        return CreateSessionWithMessageResponse(
            session=session,
            user_message=user_msg_response,
            assistant_message=assistant_msg_response
        )

