from fastapi import APIRouter, Depends
from app.api.deps import get_current_user, get_current_admin_user
from app.models.user import User

router = APIRouter(prefix="/protected", tags=["Protected"])

@router.get("/user-only")
async def user_endpoint(
    current_user: User = Depends(get_current_user)
):
    """
    Endpoint accessible a tous les utilisateurs authentifies.
    """
    return {
        "message": "You are authentified!",
        "user": current_user.username,
        "role": "user"
    }

@router.get("/admin-only")
async def admin_endpoint(
        current_user: User = Depends(get_current_admin_user)
):
    """
    Endpoint accessible uniquement aux administrateurs.
    """
    return {
        "message": "You are authentified as an admin!",
        "user": current_user.username,
        "privilege": ["manage_users", "view_logs", "configure_system"]
    }

@router.get("/public")
async def public_endpoint():
    """
    Endpoint accessible a tous les utilisateurs, meme non authentifies.
    """
    return {
        "message": "This is a public endpoint accessible to everyone."
    }