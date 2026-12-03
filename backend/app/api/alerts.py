from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.api.deps import get_db, get_current_user, get_current_tenant
from app.models.alert import Alert, AlertSeverity, AlertStatus
from app.models.user import User
from app.schemas.alert import AlertResponse, AlertCreate, AlertUpdate, AlertListResponse


router = APIRouter(prefix='/alerts', tags=['alerts'])


@router.get('', response_model=AlertListResponse)
def list_alerts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant),
    severity: Optional[AlertSeverity] = Query(None),
    status: Optional[AlertStatus] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    # TENANT ISOLATION: Always filter by tenant_id
    query = db.query(Alert).filter(Alert.tenant_id == current_tenant.id)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    if status:
        query = query.filter(Alert.status == status)
    
    total = query.count()
    alerts = query.order_by(Alert.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        'alerts': alerts,
        'total': total,
        'page': page,
        'page_size': page_size,
    }


@router.get('/{alert_id}', response_model=AlertResponse)
def get_alert(
    alert_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant),
):
    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.tenant_id == current_tenant.id  # TENANT ISOLATION
    ).first()
    if not alert:
        raise HTTPException(status_code=404, detail='Alert not found')
    return alert


@router.post('', response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
def create_alert(
    alert_in: AlertCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant),
):
    alert = Alert(**alert_in.model_dump(), tenant_id=current_tenant.id)
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


@router.patch('/{alert_id}', response_model=AlertResponse)
def update_alert(
    alert_id: str,
    alert_in: AlertUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant),
):
    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.tenant_id == current_tenant.id
    ).first()
    if not alert:
        raise HTTPException(status_code=404, detail='Alert not found')
    
    for field, value in alert_in.model_dump(exclude_unset=True).items():
        setattr(alert, field, value)
    
    db.commit()
    db.refresh(alert)
    return alert
