from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.models.user import User


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class TokenData(BaseModel):
    user_id: Optional[str] = None
    tenant_id: Optional[str] = None
    email: Optional[EmailStr] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: Optional[str] = None
    role: str
    tenant_id: str
    tenant_name: str
    tenant_slug: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
