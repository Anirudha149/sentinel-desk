from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from uuid import UUID

from app.api.deps import get_db, get_current_user, get_current_tenant
from app.models.user import User


router = APIRouter(prefix='/users', tags=['users'])


class UserListResponse(BaseModel):
    id: UUID
    email: str
    full_name: str | None
    role: str
    tenant_id: UUID

    class Config:
        from_attributes = True


@router.get('', response_model=List[UserListResponse])
def list_users(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant),
):
    users = db.query(User).filter(User.tenant_id == current_tenant.id, User.is_active == True).all()
    return users