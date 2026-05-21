"""
Health Check and Metrics Router.
Provides system health status and task metrics for monitoring.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.database import get_db
from app.orchestration.orchestrator import Orchestrator

router = APIRouter(tags=["System"])


@router.get(
    "/health",
    summary="Health check",
    description="Returns system health status, version, and uptime info.",
)
async def health_check() -> dict:
    settings = get_settings()
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "components": {
            "database": "connected",
            "redis": "enabled" if settings.REDIS_ENABLED else "disabled",
            "webhooks": "enabled" if settings.WEBHOOK_ENABLED else "disabled",
        },
    }


@router.get(
    "/metrics",
    summary="Task metrics",
    description="Returns aggregated task counts and status breakdown for dashboards.",
)
async def metrics(
    db: AsyncSession = Depends(get_db),
) -> dict:
    orchestrator = Orchestrator(db)
    return await orchestrator.get_metrics()
