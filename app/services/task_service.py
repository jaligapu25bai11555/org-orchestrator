"""
Task Service — core business logic for task CRUD and lifecycle transitions.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.task import Task
from app.models.audit_log import AuditLog
from app.schemas.map_schema import MAPIngestRequest
from app.schemas.task_schema import TaskListQueryParams
from app.services.router_service import RoutingDecision, get_router


class TaskService:
    """Manages task creation, retrieval, and status transitions."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ── Creation ────────────────────────────────────────────────────────────

    async def create_from_map(self, map_request: MAPIngestRequest) -> Task:
        """Ingest a MAP, route it, and persist the resulting task."""
        # Route the task
        router = get_router()
        decision: RoutingDecision = router.route(map_request.category, map_request.priority)

        # Calculate deadline
        now = datetime.now(timezone.utc)
        deadline_at = now + timedelta(days=map_request.deadline_days)

        # Create task
        task = Task(
            title=map_request.title,
            description=map_request.description,
            category=map_request.category.strip().lower(),
            priority=map_request.priority.strip().lower(),
            severity=decision.severity,
            status="assigned",
            source=map_request.source,
            department=decision.department,
            assigned_manager=decision.manager,
            manager_email=decision.manager_email,
            division=decision.division,
            deadline_days=map_request.deadline_days,
            deadline_at=deadline_at,
            routing_method=decision.routing_method,
        )

        self.db.add(task)
        await self.db.flush()  # generate ID

        # Audit: task created
        self.db.add(
            AuditLog(
                task_id=task.id,
                action="task_created",
                actor="nlp_jurist_agent",
                details=f"MAP ingested from source: {map_request.source}",
                new_state="assigned",
            )
        )

        # Audit: task assigned
        self.db.add(
            AuditLog(
                task_id=task.id,
                action="task_assigned",
                actor="routing_engine",
                details=(
                    f"Routed to {decision.department} — manager: {decision.manager} "
                    f"(routing: {decision.routing_method})"
                ),
                new_state="assigned",
            )
        )

        await self.db.flush()
        return task

    # ── Retrieval ───────────────────────────────────────────────────────────

    async def get_by_id(self, task_id: str) -> Optional[Task]:
        """Fetch a single task by ID with eager-loaded relationships."""
        stmt = (
            select(Task)
            .options(selectinload(Task.audit_logs), selectinload(Task.escalation_events))
            .where(Task.id == task_id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_tasks(self, params: TaskListQueryParams) -> tuple[list[Task], int]:
        """Paginated task listing with optional filters."""
        base_query = select(Task).options(
            selectinload(Task.audit_logs), selectinload(Task.escalation_events)
        )
        count_query = select(func.count(Task.id))

        # Apply filters
        if params.status:
            base_query = base_query.where(Task.status == params.status)
            count_query = count_query.where(Task.status == params.status)
        if params.department:
            base_query = base_query.where(Task.department == params.department)
            count_query = count_query.where(Task.department == params.department)
        if params.priority:
            base_query = base_query.where(Task.priority == params.priority)
            count_query = count_query.where(Task.priority == params.priority)
        if params.category:
            base_query = base_query.where(Task.category == params.category)
            count_query = count_query.where(Task.category == params.category)

        # Get total count
        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        # Apply pagination
        offset = (params.page - 1) * params.page_size
        base_query = base_query.order_by(Task.created_at.desc()).offset(offset).limit(params.page_size)

        result = await self.db.execute(base_query)
        tasks = list(result.scalars().all())

        return tasks, total

    # ── Lifecycle transitions ───────────────────────────────────────────────

    async def start_task(self, task_id: str) -> Optional[Task]:
        """Transition task from assigned → in_progress."""
        task = await self.get_by_id(task_id)
        if task is None:
            return None

        previous = task.status
        task.status = "in_progress"
        task.progress_pct = 10.0

        self.db.add(
            AuditLog(
                task_id=task.id,
                action="task_started",
                actor="system",
                details="Task execution started",
                previous_state=previous,
                new_state="in_progress",
            )
        )
        await self.db.flush()
        return task

    async def complete_task(self, task_id: str) -> Optional[Task]:
        """Transition task to pending_validation (awaiting Auto-Auditor review)."""
        task = await self.get_by_id(task_id)
        if task is None:
            return None

        previous = task.status
        task.status = "pending_validation"
        task.progress_pct = 90.0

        self.db.add(
            AuditLog(
                task_id=task.id,
                action="task_completed",
                actor="system",
                details="Task marked complete, awaiting validation from Auto-Auditor",
                previous_state=previous,
                new_state="pending_validation",
            )
        )
        await self.db.flush()
        return task

    async def set_verified(self, task_id: str, details: str) -> Optional[Task]:
        """Mark a task as verified after passing audit."""
        task = await self.get_by_id(task_id)
        if task is None:
            return None

        previous = task.status
        task.status = "verified"
        task.progress_pct = 100.0

        self.db.add(
            AuditLog(
                task_id=task.id,
                action="validation_passed",
                actor="auto_auditor_agent",
                details=details,
                previous_state=previous,
                new_state="verified",
            )
        )
        await self.db.flush()
        return task

    async def set_failed_audit(self, task_id: str, details: str) -> Optional[Task]:
        """Mark a task as failed audit."""
        task = await self.get_by_id(task_id)
        if task is None:
            return None

        previous = task.status
        task.status = "failed_audit"

        self.db.add(
            AuditLog(
                task_id=task.id,
                action="validation_failed",
                actor="auto_auditor_agent",
                details=details,
                previous_state=previous,
                new_state="failed_audit",
            )
        )
        await self.db.flush()
        return task

    async def set_escalated(self, task_id: str) -> Optional[Task]:
        """Mark a task as escalated."""
        task = await self.get_by_id(task_id)
        if task is None:
            return None

        previous = task.status
        task.status = "escalated"

        self.db.add(
            AuditLog(
                task_id=task.id,
                action="task_escalated",
                actor="system",
                details="Task escalated due to deadline breach or audit failure",
                previous_state=previous,
                new_state="escalated",
            )
        )
        await self.db.flush()
        return task

    # ── Metrics helpers ─────────────────────────────────────────────────────

    async def count_by_status(self) -> dict[str, int]:
        """Count tasks grouped by status."""
        stmt = select(Task.status, func.count(Task.id)).group_by(Task.status)
        result = await self.db.execute(stmt)
        return {row[0]: row[1] for row in result.all()}

    async def total_count(self) -> int:
        """Return total task count."""
        result = await self.db.execute(select(func.count(Task.id)))
        return result.scalar_one()

    async def overdue_tasks(self) -> list[Task]:
        """Find tasks past their deadline that are not yet verified or escalated."""
        now = datetime.now(timezone.utc)
        active_statuses = ["assigned", "in_progress", "pending_validation", "failed_audit"]
        stmt = (
            select(Task)
            .where(Task.deadline_at < now)
            .where(Task.status.in_(active_statuses))
            .order_by(Task.deadline_at.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
