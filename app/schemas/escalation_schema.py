"""
Pydantic schemas for escalation-related requests.
"""

from pydantic import BaseModel, Field
from typing import Optional


class EscalateRequest(BaseModel):
    """Optional payload when manually escalating a task."""

    reason: Optional[str] = Field(
        default="Manual escalation requested",
        max_length=2000,
        description="Reason for escalation",
    )
