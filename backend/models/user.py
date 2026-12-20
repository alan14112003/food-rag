from pydantic import Field
from typing import List
from datetime import datetime
from dtos.user import UserBase

class UserInDB(UserBase):
    id: str = Field(..., alias="_id")
    google_id: str
    liked_recipes: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
