from fastapi import APIRouter, Query, HTTPException, Body
from typing import List, Optional
from controllers.recipe_controller import RecipeController
from dtos.recipe import RecipeResponse, AiGuideRequest, AiGuideResponse
from dtos.search_dto import SearchResponse

router = APIRouter(prefix="/recipes", tags=["Recipes"])

@router.get("/search", response_model=SearchResponse)
async def search_recipes(
    query: Optional[str] = Query(None, description="Natural language query or list of ingredients"),
    top_k: int = Query(10, ge=1, le=50)
):
    """
    Search for recipes based on ingredients or natural language query.
    Returns LLM response and list of matching recipes.
    """
    if not query:
        raise HTTPException(status_code=400, detail="Query is required")
        
    return RecipeController.search_recipes(query, top_k)

@router.get("/random", response_model=List[RecipeResponse])
async def get_random_recipes(limit: int = Query(10, ge=1, le=50)):
    """
    Get random recipes.
    """
    return RecipeController.get_random_recipes(limit)

@router.get("/{recipe_id}", response_model=RecipeResponse)
async def get_recipe_details(recipe_id: str):
    """
    Get details of a specific recipe.
    """
    recipe = RecipeController.get_recipe_details(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe

@router.post("/{recipe_id}/ai-guide", response_model=AiGuideResponse)
async def generate_recipe_ai_guide(
    recipe_id: str,
    request: AiGuideRequest = Body(default_factory=AiGuideRequest)
):
    """
    Generate or fetch a detailed step-by-step AI cooking guide for a recipe.
    """
    guide = RecipeController.generate_ai_guide(
        recipe_id=recipe_id,
        language=request.language or "vi",
        force_refresh=request.force_refresh or False
    )
    if not guide:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return guide
