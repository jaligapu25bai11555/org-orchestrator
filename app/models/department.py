"""
Department model — organizational unit responsible for compliance tasks.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.orm import relationship

from app.models.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _generate_uuid() -> str:
    return str(uuid.uuid4())


class Department(Base):
    """An organizational department that can own compliance tasks."""

    __tablename__ = "departments"

    id: str = Column(String(36), primary_key=True, default=_generate_uuid)
    name: str = Column(String(200), unique=True, nullable=False, index=True)
    division: str = Column(String(200), nullable=True)
    description: str = Column(Text, nullable=True)
    created_at: datetime = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    # Relationships
    managers = relationship("Manager", back_populates="department", lazy="noload")

    def __repr__(self) -> str:
        return f"<Department name='{self.name}'>"
