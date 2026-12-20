from pydantic import Field
from typing import Optional
from dtos.recipe import RecipeBase

class RecipeInDB(RecipeBase):
    id: str = Field(..., alias="_id")
    cleaned_ingredients: Optional[str] = None
    
    class Config:
        populate_by_name = True
