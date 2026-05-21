"""
AuditLogger Utility — Centralised factory for creating AuditLog records.
All services use this helper so audit events are consistent in format.
"""

import json
import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog

logger = logging.getLogger(__name__)


class AuditLogger:
    """
    Convenience wrapper for creating audit log records within the current
    database session.  Does NOT commit — callers must commit after their
    full unit of work is complete.
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    def log(
        self,
        action: str,
        task_id:  Optional[str] = None,
        actor:    str = "Org-Orchestrator",
        details:  Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> AuditLog:
        """
        Create and stage an audit log entry in the current session.

        Args:
            action:   Event type constant (e.g. "TASK_CREATED", "TASK_ESCALATED").
            task_id:  Associated task UUID.  None for system-level events.
            actor:    Who/what triggered the event.
            details:  Human-readable narrative.
            metadata: Arbitrary dict — serialised as JSON for structured storage.

        Returns:
            AuditLog instance (not yet committed).
        """
        entry = AuditLog(
            task_id=task_id,
            action=action,
            actor=actor,
            details=details,
            metadata_json=json.dumps(metadata) if metadata else None,
        )
        self.db.add(entry)

        # Mirror to Python logging for real-time observability
        logger.info(
            "[AUDIT] %s | task=%s | actor=%s | %s",
            action, task_id, actor, details or "",
        )

        return entry
