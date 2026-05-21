"""
Audit Service — utility for querying and generating audit trail entries.
"""

import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog

logger = logging.getLogger("org_orchestrator.audit")


class AuditService:
    """Provides audit trail operations — query and log."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def log(
        self,
        task_id: str,
        action: str,
        actor: str = "system",
        details: Optional[str] = None,
        previous_state: Optional[str] = None,
        new_state: Optional[str] = None,
    ) -> AuditLog:
        """Create an audit log entry."""
        entry = AuditLog(
            task_id=task_id,
            action=action,
            actor=actor,
            details=details,
            previous_state=previous_state,
            new_state=new_state,
        )
        self.db.add(entry)
        await self.db.flush()

        logger.info(
            "AUDIT | task=%s action=%s actor=%s state=%s→%s",
            task_id,
            action,
            actor,
            previous_state or "—",
            new_state or "—",
        )
        return entry

    async def get_logs_for_task(self, task_id: str) -> list[AuditLog]:
        """Retrieve all audit logs for a given task, ordered chronologically."""
        stmt = (
            select(AuditLog)
            .where(AuditLog.task_id == task_id)
            .order_by(AuditLog.created_at.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_recent_logs(self, limit: int = 50) -> list[AuditLog]:
        """Retrieve the most recent audit log entries across all tasks."""
        stmt = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
