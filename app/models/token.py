from datetime import datetime

from pydantic import BaseModel, ConfigDict
from typing import Optional

class Token(BaseModel):
    """Model for access and refresh tokens."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    """Model for token data."""
    user_id: int
    username: str
    email: str
    role: str
    exp: Optional[int] = None

class LoginRequest(BaseModel):
    """Model for login request."""
    username: str
    password: str

class RefreshTokenRequest(BaseModel):
    """Model for refresh token request."""
    refresh_token: str

class UserCreate(BaseModel):
    """Model for creating a new user."""
    email: str
    username: str
    password: str
    full_name: Optional[str] = None

class UserResponse(BaseModel):
    """Model for user response."""
    # model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    username: str
    full_name: Optional[str]
    is_active: bool
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True

