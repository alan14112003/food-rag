from pydantic import BaseModel
from typing import List
from .recipe import RecipeResponse

class SearchResponse(BaseModel):
    llm_response: str
    recipes: List[RecipeResponse]
