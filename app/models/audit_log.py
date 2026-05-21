"""
AuditLog model — immutable record of every significant system action.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import relationship

from app.models.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _generate_uuid() -> str:
    return str(uuid.uuid4())


class AuditLog(Base):
    """Immutable audit trail entry for compliance tracking."""

    __tablename__ = "audit_logs"

    id: str = Column(String(36), primary_key=True, default=_generate_uuid)
    task_id: str = Column(String(36), ForeignKey("tasks.id"), nullable=False, index=True)
    action: str = Column(String(100), nullable=False, index=True)  # e.g. task_created, task_assigned
    actor: str = Column(String(200), nullable=False, default="system")  # who performed the action
    details: str = Column(Text, nullable=True)  # JSON or free-text details
    previous_state: str = Column(String(50), nullable=True)  # previous status
    new_state: str = Column(String(50), nullable=True)  # new status
    created_at: datetime = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    # Relationships
    task = relationship("Task", back_populates="audit_logs")

    def __repr__(self) -> str:
        return f"<AuditLog id={self.id} action='{self.action}' task_id={self.task_id}>"
