from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user, get_current_tenant
from app.core.config import settings
from app.core.security import verify_password, create_access_token
from app.models.user import User
from app.models.tenant import Tenant
from app.schemas.auth import Token, LoginRequest, UserResponse


router = APIRouter(prefix='/auth', tags=['auth'])


@router.post('/login', response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Incorrect email or password',
            headers={'WWW-Authenticate': 'Bearer'},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail='Inactive user')
    
    tenant = db.query(Tenant).filter(Tenant.id == user.tenant_id).first()
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            'sub': str(user.id),
            'tenant_id': str(user.tenant_id),
            'email': user.email,
            'role': user.role,
        },
        expires_delta=access_token_expires,
    )
    return {'access_token': access_token, 'token_type': 'bearer'}


@router.get('/me', response_model=UserResponse)
def read_users_me(
    current_user: User = Depends(get_current_user),
    current_tenant: Tenant = Depends(get_current_tenant),
):
    return {
        'id': str(current_user.id),
        'email': current_user.email,
        'full_name': current_user.full_name,
        'role': current_user.role,
        'tenant_id': str(current_user.tenant_id),
        'tenant_name': current_tenant.name,
        'tenant_slug': current_tenant.slug,
        'is_active': current_user.is_active,
        'created_at': current_user.created_at,
    }
