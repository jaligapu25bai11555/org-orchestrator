"""
Pydantic schemas for Task responses and queries.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AuditLogResponse(BaseModel):
    """Audit log entry in task responses."""

    id: str
    action: str
    actor: str
    details: Optional[str] = None
    previous_state: Optional[str] = None
    new_state: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class EscalationEventResponse(BaseModel):
    """Escalation event in task responses."""

    id: str
    reason: str
    previous_severity: int
    new_severity: int
    previous_manager: Optional[str] = None
    escalated_to: Optional[str] = None
    escalated_to_email: Optional[str] = None
    triggered_by: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskResponse(BaseModel):
    """Full task response — dashboard-ready with audit trail."""

    id: str
    title: str
    description: Optional[str] = None
    category: str
    priority: str
    severity: int
    status: str
    source: Optional[str] = None
    department: Optional[str] = None
    assigned_manager: Optional[str] = None
    manager_email: Optional[str] = None
    division: Optional[str] = None
    deadline_days: int
    deadline_at: Optional[datetime] = None
    escalation_count: int = 0
    progress_pct: float = 0.0
    routing_method: Optional[str] = None  # exact | keyword | fallback
    created_at: datetime
    updated_at: datetime
    audit_history: list[AuditLogResponse] = Field(default_factory=list)
    escalation_history: list[EscalationEventResponse] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    """Paginated task list response."""

    tasks: list[TaskResponse]
    total: int
    page: int
    page_size: int


class TaskListQueryParams(BaseModel):
    """Query parameters for listing tasks."""

    status: Optional[str] = None
    department: Optional[str] = None
    priority: Optional[str] = None
    category: Optional[str] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
