from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError
from sqlalchemy.orm import Session
from datetime import timedelta

from app.core.database import get_db
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.models.token import Token, RefreshTokenRequest, UserCreate, UserResponse
from app.crud.user import create_user, authenticate_user, get_user_by_email, get_user_by_username
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/register", response_model=UserResponse)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new user.
    """
    # Verification if the username or email already exists
    if get_user_by_username(db, username=user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    if get_user_by_email(db, email=user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create the user
    user = create_user(
        db,
        User(
            email=user_data.email,
            username=user_data.username,
            hashed_password=user_data.password,
            full_name=user_data.full_name,
        ),
    )

    return user

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Authenticate a user and return access and refresh tokens.
    """
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # create access and refresh tokens
    token_data = {
        "sub": str(user.id),
        "username": user.username,
        "email": user.email,
        "role": "admin" if user.is_admin else "user"
    }

    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/refresh", response_model=Token)
async def refresh_token(
        request: RefreshTokenRequest,
        db: Session = Depends(get_db)
):
    """
    Refresh the access token.
    """
    try:
        payload = decode_token(request.refresh_token)

        # Check if the token is a refresh token
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
            )

        user_id = payload.get("sub")
        if not user_id:
            raise ValueError("Missing user ID")

        # Check if the user exists
        user = get_user_by_username(db, username=payload.get("username"))
        if not user or not user.is_active:
            raise ValueError("User not found or inactive")

        # Create a new access token
        token_data = {
            "sub": str(user.id),
            "username": user.username,
            "email": user.email,
            "role": "admin" if user.is_active else "user"
         }

        new_access_token = create_access_token(token_data)
        new_refresh_token = create_refresh_token(token_data)

        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }

    except (JWTError, ValueError) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid refresh token: {str(e)}"
        )

@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user)
):
    """
    Logout the current user.
    """
    # Here you can implement token revocation logic if needed
    return {"message": f"User {current_user.username} logged out successfully."}

@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user)
):
    """
    Get the current logged-in user's information.
    """
    return current_user