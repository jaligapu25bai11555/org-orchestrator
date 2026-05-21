"""
Background Deadline Watcher.
Periodically scans for overdue tasks and auto-escalates them.
Runs as an asyncio background task within the FastAPI lifespan.
"""

import asyncio
import logging

from app.config.settings import get_settings
from app.database import async_session_factory
from app.escalation.escalation_service import EscalationService
from app.services.task_service import TaskService

logger = logging.getLogger("org_orchestrator.deadline_watcher")


async def run_deadline_watcher() -> None:
    """
    Infinite loop that checks for overdue tasks and escalates them.
    Designed to run as a background task in the FastAPI lifespan.
    """
    settings = get_settings()
    interval = settings.DEADLINE_CHECK_INTERVAL_SECONDS

    logger.info("⏰ Deadline watcher started (interval: %ds)", interval)

    while True:
        try:
            async with async_session_factory() as db:
                task_service = TaskService(db)
                escalation_service = EscalationService(db)

                overdue_tasks = await task_service.overdue_tasks()

                if overdue_tasks:
                    logger.warning(
                        "Found %d overdue task(s) — initiating auto-escalation",
                        len(overdue_tasks),
                    )

                for task in overdue_tasks:
                    try:
                        await escalation_service.escalate(
                            task,
                            reason="Deadline exceeded — automatic escalation",
                            triggered_by="deadline_watcher",
                        )
                        logger.info("Auto-escalated task %s ('%s')", task.id, task.title)
                    except Exception as exc:
                        logger.error(
                            "Failed to escalate task %s: %s",
                            task.id,
                            exc,
                            exc_info=True,
                        )

                await db.commit()

        except Exception as exc:
            logger.error("Deadline watcher cycle error: %s", exc, exc_info=True)

        await asyncio.sleep(interval)
