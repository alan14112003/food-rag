from fastapi import APIRouter, Body
from controllers.auth_controller import AuthController

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/google")
async def google_login(token: str = Body(..., embed=True)):
    """
    Login with Google ID Token.
    """
    return await AuthController.google_login(token)
