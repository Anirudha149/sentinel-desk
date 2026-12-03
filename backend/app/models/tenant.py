from sqlalchemy import Column, String, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.db.base import Base


class Tenant(Base):
    __tablename__ = 'tenants'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False, unique=True)
    slug = Column(String(50), nullable=False, unique=True)  # for URLs: acme-corp
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    users = relationship('User', back_populates='tenant', cascade='all, delete-orphan')
    alerts = relationship('Alert', back_populates='tenant', cascade='all, delete-orphan')
    cases = relationship('Case', back_populates='tenant', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Tenant {self.name}>'
