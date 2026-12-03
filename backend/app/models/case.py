from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Enum as SQLEnum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
import enum
from app.db.base import Base


class CaseStatus(str, enum.Enum):
    open = 'open'
    in_progress = 'in_progress'
    awaiting_info = 'awaiting_info'
    resolved = 'resolved'
    closed = 'closed'


class CasePriority(str, enum.Enum):
    low = 'low'
    medium = 'medium'
    high = 'high'
    critical = 'critical'


class Case(Base):
    __tablename__ = 'cases'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    alert_id = Column(UUID(as_uuid=True), ForeignKey('alerts.id', ondelete='SET NULL'), nullable=True, unique=True)
    assignee_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(SQLEnum(CaseStatus), nullable=False, default=CaseStatus.open, index=True)
    priority = Column(SQLEnum(CasePriority), nullable=False, default=CasePriority.medium)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    tenant = relationship('Tenant', back_populates='cases')
    alert = relationship('Alert', back_populates='case')
    assignee = relationship('User', back_populates='assigned_cases', foreign_keys=[assignee_id])

    def __repr__(self):
        return f'<Case {self.title} [{self.status}]>'
