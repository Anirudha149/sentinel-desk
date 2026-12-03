from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.alert import AlertSeverity, AlertStatus


class AlertBase(BaseModel):
    title: str
    description: Optional[str] = None
    severity: AlertSeverity
    status: AlertStatus = AlertStatus.open
    source: Optional[str] = None
    source_event_id: Optional[str] = None
    raw_data: Optional[str] = None


class AlertCreate(AlertBase):
    pass


class AlertUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    severity: Optional[AlertSeverity] = None
    status: Optional[AlertStatus] = None
    source: Optional[str] = None
    source_event_id: Optional[str] = None
    raw_data: Optional[str] = None


class AlertResponse(AlertBase):
    id: UUID
    tenant_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AlertListResponse(BaseModel):
    alerts: list[AlertResponse]
    total: int
    page: int
    page_size: int
