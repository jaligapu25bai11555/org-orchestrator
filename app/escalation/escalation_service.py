"""
Escalation Engine.
Handles automatic and manual escalation of compliance tasks that exceed deadlines
or fail audit validation.
"""

import logging
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.org_hierarchy import ORG_HIERARCHY
from app.models.audit_log import AuditLog
from app.models.escalation_event import EscalationEvent
from app.models.task import Task
from app.services.notification_service import get_notification_service

logger = logging.getLogger("org_orchestrator.escalation")

# Severity increases by this much on each escalation
SEVERITY_INCREMENT = 3
MAX_SEVERITY = 10


class EscalationService:
    """Manages task escalation logic — severity bumps, reassignment, and logging."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def escalate(
        self,
        task: Task,
        reason: str,
        triggered_by: str = "system",
    ) -> EscalationEvent:
        """Escalate a task: increase severity, reassign, log event."""
        previous_severity = task.severity
        new_severity = min(task.severity + SEVERITY_INCREMENT, MAX_SEVERITY)
        previous_manager = task.assigned_manager

        # Find escalation contact from org hierarchy
        escalation_manager: Optional[str] = None
        escalation_email: Optional[str] = None

        if task.department and task.department in ORG_HIERARCHY:
            dept_info = ORG_HIERARCHY[task.department]
            escalation_manager = dept_info.get("escalation_manager")
            escalation_email = dept_info.get("escalation_email")

        # Update task
        task.severity = new_severity
        task.status = "escalated"
        task.escalation_count += 1

        if escalation_manager:
            task.assigned_manager = escalation_manager
            task.manager_email = escalation_email

        # Create escalation event record
        event = EscalationEvent(
            task_id=task.id,
            reason=reason,
            previous_severity=previous_severity,
            new_severity=new_severity,
            previous_manager=previous_manager,
            escalated_to=escalation_manager or previous_manager,
            escalated_to_email=escalation_email,
            triggered_by=triggered_by,
        )
        self.db.add(event)

        # Audit log
        self.db.add(
            AuditLog(
                task_id=task.id,
                action="escalation_triggered",
                actor=triggered_by,
                details=(
                    f"Reason: {reason}. "
                    f"Severity: {previous_severity} → {new_severity}. "
                    f"Reassigned to: {escalation_manager or 'N/A'}"
                ),
                previous_state=task.status,
                new_state="escalated",
            )
        )

        await self.db.flush()

        # Send notification (simulated)
        notifier = get_notification_service()
        notifier.send(
            recipient=escalation_manager or previous_manager or "unknown",
            subject=f"[ESCALATION] Task '{task.title}' requires attention",
            body=(
                f"Task has been escalated.\n"
                f"Reason: {reason}\n"
                f"New severity: {new_severity}/10\n"
                f"Department: {task.department}"
            ),
        )

        logger.warning(
            "Task %s escalated | severity: %d→%d | to: %s",
            task.id,
            previous_severity,
            new_severity,
            escalation_manager,
        )

        return event
