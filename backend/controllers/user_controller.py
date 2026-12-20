from core.db import db
from dtos.user import UserResponse
from typing import List
from controllers.recipe_controller import RecipeController
from dtos.recipe import RecipeResponse

class UserController:
    @staticmethod
    def get_user_likes(user_id: str) -> List[RecipeResponse]:
        users_collection = db.get_collection("users")
        user = users_collection.find_one({"_id": user_id})
        
        if not user or "liked_recipes" not in user:
            return []
            
        recipes = []
        for recipe_id in user["liked_recipes"]:
            recipe = RecipeController.get_recipe_details(recipe_id)
            if recipe:
                recipes.append(recipe)
        return recipes

    @staticmethod
    def toggle_like(user_id: str, recipe_id: str) -> bool:
        users_collection = db.get_collection("users")
        user = users_collection.find_one({"_id": user_id})
        
        if not user:
            return False
            
        liked_recipes = user.get("liked_recipes", [])
        
        if recipe_id in liked_recipes:
            users_collection.update_one(
                {"_id": user_id},
                {"$pull": {"liked_recipes": recipe_id}}
            )
            return False # Unliked
        else:
            users_collection.update_one(
                {"_id": user_id},
                {"$addToSet": {"liked_recipes": recipe_id}}
            )
            return True # Liked
