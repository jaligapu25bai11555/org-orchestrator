"""
Central Orchestrator — coordinates MAP ingestion, routing, lifecycle, and escalation.
This is the top-level façade that routers call into.
"""

import logging
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.escalation.escalation_service import EscalationService
from app.schemas.map_schema import MAPIngestRequest
from app.schemas.task_schema import TaskListQueryParams, TaskResponse, TaskListResponse
from app.schemas.validation_schema import ValidationResultRequest
from app.services.task_service import TaskService
from app.services.webhook_service import get_webhook_service
from app.models.task import Task

logger = logging.getLogger("org_orchestrator.orchestrator")


def _task_to_response(task: Task) -> TaskResponse:
    """Convert a Task ORM object to a TaskResponse schema."""
    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        category=task.category,
        priority=task.priority,
        severity=task.severity,
        status=task.status,
        source=task.source,
        department=task.department,
        assigned_manager=task.assigned_manager,
        manager_email=task.manager_email,
        division=task.division,
        deadline_days=task.deadline_days,
        deadline_at=task.deadline_at,
        escalation_count=task.escalation_count,
        progress_pct=task.progress_pct,
        routing_method=task.routing_method,
        created_at=task.created_at,
        updated_at=task.updated_at,
        audit_history=[log for log in (task.audit_logs or [])],
        escalation_history=[evt for evt in (task.escalation_events or [])],
    )


class Orchestrator:
    """High-level orchestration façade used by API routers."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.task_service = TaskService(db)
        self.escalation_service = EscalationService(db)
        self.webhook = get_webhook_service()

    # ── MAP Ingestion ───────────────────────────────────────────────────────

    async def ingest_map(self, request: MAPIngestRequest) -> TaskResponse:
        """Full MAP ingestion pipeline: validate → route → persist → return."""
        logger.info("Ingesting MAP: '%s' [%s/%s]", request.title, request.category, request.priority)

        task = await self.task_service.create_from_map(request)

        # Fire webhook
        await self.webhook.fire(
            "map_ingested",
            {"task_id": task.id, "title": task.title, "department": task.department},
        )

        logger.info(
            "MAP ingested → Task %s assigned to %s (%s)",
            task.id,
            task.assigned_manager,
            task.department,
        )

        # Re-fetch with relationships loaded via selectinload
        task = await self.task_service.get_by_id(task.id)
        return _task_to_response(task)

    # ── Task retrieval ──────────────────────────────────────────────────────

    async def get_task(self, task_id: str) -> Optional[TaskResponse]:
        """Retrieve a single task with full audit and escalation history."""
        task = await self.task_service.get_by_id(task_id)
        if task is None:
            return None
        return _task_to_response(task)

    async def list_tasks(self, params: TaskListQueryParams) -> TaskListResponse:
        """List tasks with pagination and filtering."""
        tasks, total = await self.task_service.list_tasks(params)
        return TaskListResponse(
            tasks=[_task_to_response(t) for t in tasks],
            total=total,
            page=params.page,
            page_size=params.page_size,
        )

    # ── Lifecycle ───────────────────────────────────────────────────────────

    async def start_task(self, task_id: str) -> Optional[TaskResponse]:
        """Start execution of a task."""
        task = await self.task_service.start_task(task_id)
        if task is None:
            return None
        await self.webhook.fire("task_started", {"task_id": task_id})
        # Re-fetch with relationships
        task = await self.task_service.get_by_id(task_id)
        return _task_to_response(task)

    async def complete_task(self, task_id: str) -> Optional[TaskResponse]:
        """Complete a task and send for validation."""
        task = await self.task_service.complete_task(task_id)
        if task is None:
            return None
        await self.webhook.fire("task_completed", {"task_id": task_id})
        # Re-fetch with relationships
        task = await self.task_service.get_by_id(task_id)
        return _task_to_response(task)

    async def escalate_task(self, task_id: str, reason: str = "Manual escalation") -> Optional[TaskResponse]:
        """Manually escalate a task."""
        task = await self.task_service.get_by_id(task_id)
        if task is None:
            return None

        await self.escalation_service.escalate(task, reason=reason, triggered_by="manual")
        await self.webhook.fire("task_escalated", {"task_id": task_id, "reason": reason})

        # Re-fetch to get updated state
        task = await self.task_service.get_by_id(task_id)
        return _task_to_response(task) if task else None

    # ── Validation ──────────────────────────────────────────────────────────

    async def submit_validation(self, task_id: str, request: ValidationResultRequest) -> Optional[TaskResponse]:
        """Process validation result from Auto-Auditor."""
        if request.result == "passed":
            task = await self.task_service.set_verified(task_id, request.details)
            if task:
                await self.webhook.fire("task_verified", {"task_id": task_id})
        else:
            task = await self.task_service.set_failed_audit(task_id, request.details)
            if task:
                # Auto-escalate on audit failure
                await self.escalation_service.escalate(
                    task,
                    reason=f"Audit failed: {request.details}",
                    triggered_by="audit_failure",
                )
                await self.webhook.fire(
                    "task_failed_audit",
                    {"task_id": task_id, "details": request.details},
                )

        # Always re-fetch with relationships for response
        task = await self.task_service.get_by_id(task_id)
        if task is None:
            return None
        return _task_to_response(task)

    # ── Metrics ─────────────────────────────────────────────────────────────

    async def get_metrics(self) -> dict:
        """Return dashboard metrics."""
        total = await self.task_service.total_count()
        by_status = await self.task_service.count_by_status()
        overdue = await self.task_service.overdue_tasks()
        return {
            "total_tasks": total,
            "by_status": by_status,
            "overdue_count": len(overdue),
            "overdue_task_ids": [t.id for t in overdue[:10]],
        }
