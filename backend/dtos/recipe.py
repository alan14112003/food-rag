from pydantic import BaseModel
from typing import List, Optional

class RecipeBase(BaseModel):
    title: str
    ingredients: str  # Stored as string in CSV/DB usually, or list if processed
    instructions: str
    image_name: Optional[str] = None

class RecipeResponse(RecipeBase):
    id: str
    similarity_score: Optional[float] = None
    matched_ingredients: Optional[List[str]] = None
    missing_ingredients: Optional[List[str]] = None

class AiGuideRequest(BaseModel):
    language: Optional[str] = "vi"
    force_refresh: Optional[bool] = False

class AiGuideResponse(BaseModel):
    recipe_id: str
    title: str
    guide: str
    language: str
    cached: bool = False
