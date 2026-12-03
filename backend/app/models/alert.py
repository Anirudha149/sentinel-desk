from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text, Enum as SQLEnum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
import enum
from app.db.base import Base


class AlertSeverity(str, enum.Enum):
    low = 'low'
    medium = 'medium'
    high = 'high'
    critical = 'critical'


class AlertStatus(str, enum.Enum):
    open = 'open'
    investigating = 'investigating'
    resolved = 'resolved'
    false_positive = 'false_positive'


class Alert(Base):
    __tablename__ = 'alerts'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    severity = Column(SQLEnum(AlertSeverity), nullable=False, default=AlertSeverity.medium)
    status = Column(SQLEnum(AlertStatus), nullable=False, default=AlertStatus.open, index=True)
    source = Column(String(100))  # e.g., 'crowdstrike', 'sentinelone', 'manual'
    source_event_id = Column(String(100))  # ID from source system
    raw_data = Column(Text)  # JSON blob of original event
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    tenant = relationship('Tenant', back_populates='alerts')
    case = relationship('Case', back_populates='alert', uselist=False)

    def __repr__(self):
        return f'<Alert {self.title} [{self.severity}]>'
