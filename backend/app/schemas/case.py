from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.case import CaseStatus, CasePriority


class CaseBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: CaseStatus = CaseStatus.open
    priority: CasePriority = CasePriority.medium
    alert_id: Optional[UUID] = None
    assignee_id: Optional[UUID] = None


class CaseCreate(CaseBase):
    pass


class CaseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[CaseStatus] = None
    priority: Optional[CasePriority] = None
    alert_id: Optional[UUID] = None
    assignee_id: Optional[UUID] = None
    resolved_at: Optional[datetime] = None


class CaseResponse(CaseBase):
    id: UUID
    tenant_id: UUID
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CaseListResponse(BaseModel):
    cases: list[CaseResponse]
    total: int
    page: int
    page_size: int
