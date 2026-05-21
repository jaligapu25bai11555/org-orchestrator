"""
Task model — represents a compliance task routed from a MAP.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import relationship

from app.models.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _generate_uuid() -> str:
    return str(uuid.uuid4())


class Task(Base):
    """A compliance task derived from a Measurable Action Point (MAP)."""

    __tablename__ = "tasks"

    id: str = Column(String(36), primary_key=True, default=_generate_uuid)
    title: str = Column(String(500), nullable=False, index=True)
    description: str = Column(Text, nullable=True)
    category: str = Column(String(100), nullable=False, index=True)
    priority: str = Column(String(20), nullable=False, index=True)  # low/medium/high/critical
    severity: int = Column(Integer, default=1)  # Numeric severity score
    status: str = Column(
        String(30), nullable=False, default="assigned", index=True
    )  # assigned | in_progress | pending_validation | verified | failed_audit | escalated
    source: str = Column(String(200), nullable=True)  # e.g. "RBI Circular"
    department: str = Column(String(200), nullable=True)
    assigned_manager: str = Column(String(200), nullable=True)
    manager_email: str = Column(String(200), nullable=True)
    division: str = Column(String(200), nullable=True)
    deadline_days: int = Column(Integer, nullable=False, default=30)
    deadline_at: datetime = Column(DateTime(timezone=True), nullable=True)
    escalation_count: int = Column(Integer, default=0)
    progress_pct: float = Column(Float, default=0.0)
    routing_method: str = Column(String(20), nullable=True)  # exact | keyword | fallback
    created_at: datetime = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at: datetime = Column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )

    # Relationships — use lazy="noload" to avoid greenlet issues in async;
    # always load via explicit selectinload() in queries.
    audit_logs = relationship("AuditLog", back_populates="task", lazy="noload", order_by="AuditLog.created_at")
    escalation_events = relationship(
        "EscalationEvent", back_populates="task", lazy="noload", order_by="EscalationEvent.created_at"
    )

    def __repr__(self) -> str:
        return f"<Task id={self.id} title='{self.title}' status={self.status}>"
