from google.oauth2 import id_token
from google.auth.transport import requests
from fastapi import HTTPException, status
from core.db import db
from models.user import UserInDB
from dtos.user import UserCreate
from utils.security import create_access_token
from core.config import Config
import os
from datetime import timedelta

class AuthController:
    @staticmethod
    async def google_login(token: str):
        try:
            # Verify Google Token - GOOGLE_CLIENT_ID must be configured
            if not Config.GOOGLE_CLIENT_ID:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="GOOGLE_CLIENT_ID is not configured. Please set it in .env file.",
                )
            
            # Add clock_skew_in_seconds to handle time synchronization issues
            id_info = id_token.verify_oauth2_token(
                token, 
                requests.Request(), 
                Config.GOOGLE_CLIENT_ID,
                clock_skew_in_seconds=5  # Allow 5 seconds tolerance for clock drift
            )

            google_id = id_info['sub']
            email = id_info['email']
            name = id_info.get('name', '')
            picture = id_info.get('picture', '')

            # Check if user exists
            users_collection = db.get_collection("users")
            user = users_collection.find_one({"email": email})

            if not user:
                # Create new user
                new_user = UserInDB(
                    _id=google_id, # Use Google ID as DB ID for simplicity or generate new ObjectId
                    google_id=google_id,
                    email=email,
                    full_name=name,
                    picture=picture
                )
                users_collection.insert_one(new_user.dict(by_alias=True))
                user = new_user.dict(by_alias=True)
            
            # Generate JWT
            access_token_expires = timedelta(minutes=60)
            access_token = create_access_token(
                data={"sub": user["email"], "id": user["_id"]},
                expires_delta=access_token_expires
            )
            
            return {
                "access_token": access_token, 
                "token_type": "bearer",
                "user": {
                    "id": user["_id"],
                    "email": user["email"],
                    "full_name": user["full_name"],
                    "picture": user["picture"]
                }
            }

        except ValueError as e:
            print(f"❌ ValueError during Google login: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Google Token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except Exception as e:
            print(f"❌ Unexpected error during Google login: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Authentication error: {str(e)}",
            )
