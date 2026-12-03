from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user, get_current_tenant
from app.models.case import Case, CaseStatus, CasePriority
from app.models.user import User
from app.schemas.case import CaseResponse, CaseCreate, CaseUpdate, CaseListResponse


router = APIRouter(prefix='/cases', tags=['cases'])


@router.get('', response_model=CaseListResponse)
def list_cases(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant),
    status: Optional[CaseStatus] = Query(None),
    priority: Optional[CasePriority] = Query(None),
    assignee_id: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    # TENANT ISOLATION: Always filter by tenant_id
    query = db.query(Case).filter(Case.tenant_id == current_tenant.id)
    
    if status:
        query = query.filter(Case.status == status)
    if priority:
        query = query.filter(Case.priority == priority)
    if assignee_id:
        query = query.filter(Case.assignee_id == assignee_id)
    
    total = query.count()
    cases = query.order_by(Case.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        'cases': cases,
        'total': total,
        'page': page,
        'page_size': page_size,
    }


@router.get('/{case_id}', response_model=CaseResponse)
def get_case(
    case_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant),
):
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.tenant_id == current_tenant.id  # TENANT ISOLATION
    ).first()
    if not case:
        raise HTTPException(status_code=404, detail='Case not found')
    return case


@router.post('', response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
def create_case(
    case_in: CaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant),
):
    # Verify alert belongs to same tenant if provided
    if case_in.alert_id:
        from app.models.alert import Alert
        alert = db.query(Alert).filter(
            Alert.id == case_in.alert_id,
            Alert.tenant_id == current_tenant.id
        ).first()
        if not alert:
            raise HTTPException(status_code=404, detail='Alert not found in this tenant')
    
    case = Case(**case_in.model_dump(), tenant_id=current_tenant.id)
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


@router.patch('/{case_id}', response_model=CaseResponse)
def update_case(
    case_id: str,
    case_in: CaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant),
):
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.tenant_id == current_tenant.id
    ).first()
    if not case:
        raise HTTPException(status_code=404, detail='Case not found')
    
    # Verify alert belongs to same tenant if changing
    if case_in.alert_id:
        from app.models.alert import Alert
        alert = db.query(Alert).filter(
            Alert.id == case_in.alert_id,
            Alert.tenant_id == current_tenant.id
        ).first()
        if not alert:
            raise HTTPException(status_code=404, detail='Alert not found in this tenant')
    
    # Set resolved_at when status changes to resolved
    from datetime import datetime, timezone
    if case_in.status == CaseStatus.resolved and case.status != CaseStatus.resolved:
        case.resolved_at = datetime.now(timezone.utc)
    
    for field, value in case_in.model_dump(exclude_unset=True).items():
        setattr(case, field, value)
    
    db.commit()
    db.refresh(case)
    return case
