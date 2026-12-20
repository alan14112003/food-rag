from fastapi import APIRouter, Depends, HTTPException
from typing import List
from dtos.recipe import RecipeResponse
from controllers.user_controller import UserController
from middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/likes", response_model=List[RecipeResponse])
async def get_user_likes(current_user: dict = Depends(get_current_user)):
    """
    Get list of recipes liked by the current user.
    """
    return UserController.get_user_likes(current_user["id"])

@router.post("/likes/{recipe_id}")
async def toggle_like(recipe_id: str, current_user: dict = Depends(get_current_user)):
    """
    Like or unlike a recipe.
    """
    is_liked = UserController.toggle_like(current_user["id"], recipe_id)
    return {"liked": is_liked, "recipe_id": recipe_id}
