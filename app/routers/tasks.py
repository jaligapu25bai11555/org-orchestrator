"""
Task Lifecycle Router.
Manages task retrieval, status transitions, escalation, and audit validation.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.orchestration.orchestrator import Orchestrator
from app.schemas.escalation_schema import EscalateRequest
from app.schemas.task_schema import TaskListQueryParams, TaskListResponse, TaskResponse
from app.schemas.validation_schema import ValidationResultRequest

router = APIRouter(prefix="/tasks", tags=["Task Lifecycle"])


# ── Retrieval ───────────────────────────────────────────────────────────────


@router.get(
    "",
    response_model=TaskListResponse,
    summary="List all tasks",
    description="Paginated and filterable list of compliance tasks.",
)
async def list_tasks(
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status"),
    department: Optional[str] = Query(None, description="Filter by department"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    category: Optional[str] = Query(None, description="Filter by category"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
) -> TaskListResponse:
    params = TaskListQueryParams(
        status=status_filter,
        department=department,
        priority=priority,
        category=category,
        page=page,
        page_size=page_size,
    )
    orchestrator = Orchestrator(db)
    return await orchestrator.list_tasks(params)


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get task details",
    description="Retrieve a single task with full audit and escalation history.",
)
async def get_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    orchestrator = Orchestrator(db)
    result = await orchestrator.get_task(task_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found")
    return result


# ── Lifecycle transitions ───────────────────────────────────────────────────


@router.post(
    "/{task_id}/start",
    response_model=TaskResponse,
    summary="Start a task",
    description="Transition a task from 'assigned' to 'in_progress'.",
)
async def start_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    orchestrator = Orchestrator(db)
    result = await orchestrator.start_task(task_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found")
    return result


@router.post(
    "/{task_id}/complete",
    response_model=TaskResponse,
    summary="Complete a task",
    description="Mark a task as complete and send it for Auto-Auditor validation.",
)
async def complete_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    orchestrator = Orchestrator(db)
    result = await orchestrator.complete_task(task_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found")
    return result


@router.post(
    "/{task_id}/escalate",
    response_model=TaskResponse,
    summary="Escalate a task",
    description="Manually escalate a task — increases severity and reassigns to higher authority.",
)
async def escalate_task(
    task_id: str,
    body: Optional[EscalateRequest] = None,
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    reason = body.reason if body and body.reason else "Manual escalation requested"
    orchestrator = Orchestrator(db)
    result = await orchestrator.escalate_task(task_id, reason=reason)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found")
    return result


# ── Auto-Auditor integration ────────────────────────────────────────────────


@router.post(
    "/{task_id}/validation-result",
    response_model=TaskResponse,
    summary="Submit validation result",
    description=(
        "Endpoint for the Auto-Auditor agent to submit validation results. "
        "A 'failed' result triggers automatic escalation."
    ),
)
async def submit_validation_result(
    task_id: str,
    request: ValidationResultRequest,
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    orchestrator = Orchestrator(db)
    result = await orchestrator.submit_validation(task_id, request)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found")
    return result
