"""
Manager model — responsible person within a department.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship

from app.models.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _generate_uuid() -> str:
    return str(uuid.uuid4())


class Manager(Base):
    """A manager who can be assigned compliance tasks."""

    __tablename__ = "managers"

    id: str = Column(String(36), primary_key=True, default=_generate_uuid)
    name: str = Column(String(200), nullable=False)
    email: str = Column(String(300), nullable=False, unique=True)
    phone: str = Column(String(50), nullable=True)
    department_id: str = Column(String(36), ForeignKey("departments.id"), nullable=False, index=True)
    is_escalation_contact: bool = Column(Boolean, default=False)
    created_at: datetime = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    # Relationships
    department = relationship("Department", back_populates="managers")

    def __repr__(self) -> str:
        return f"<Manager name='{self.name}' email='{self.email}'>"
