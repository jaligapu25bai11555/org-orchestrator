"""
EscalationEvent model — records each escalation action on a task.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.models.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _generate_uuid() -> str:
    return str(uuid.uuid4())


class EscalationEvent(Base):
    """Record of an escalation action taken on a compliance task."""

    __tablename__ = "escalation_events"

    id: str = Column(String(36), primary_key=True, default=_generate_uuid)
    task_id: str = Column(String(36), ForeignKey("tasks.id"), nullable=False, index=True)
    reason: str = Column(Text, nullable=False)
    previous_severity: int = Column(Integer, nullable=False)
    new_severity: int = Column(Integer, nullable=False)
    previous_manager: str = Column(String(200), nullable=True)
    escalated_to: str = Column(String(200), nullable=True)
    escalated_to_email: str = Column(String(300), nullable=True)
    triggered_by: str = Column(String(100), nullable=False, default="system")  # system | manual | audit_failure
    created_at: datetime = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    # Relationships
    task = relationship("Task", back_populates="escalation_events")

    def __repr__(self) -> str:
        return f"<EscalationEvent task_id={self.task_id} severity={self.previous_severity}->{self.new_severity}>"
