"""
MAP Ingestion Router.
Receives Measurable Action Points from the NLP-Jurist agent.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.orchestration.orchestrator import Orchestrator
from app.schemas.map_schema import MAPIngestRequest
from app.schemas.task_schema import TaskResponse

router = APIRouter(prefix="/maps", tags=["MAP Ingestion"])


@router.post(
    "/ingest",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a Measurable Action Point",
    description=(
        "Receives a MAP from the NLP-Jurist agent, routes it to the appropriate "
        "department, assigns a manager, and creates a tracked compliance task."
    ),
)
async def ingest_map(
    request: MAPIngestRequest,
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    orchestrator = Orchestrator(db)
    return await orchestrator.ingest_map(request)
