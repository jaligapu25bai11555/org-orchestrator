"""
Webhook Event Service.
Placeholder for outbound webhook notifications.
When enabled, fires HTTP POST to configured endpoints on key events.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Optional

from app.config.settings import get_settings

logger = logging.getLogger("org_orchestrator.webhooks")


class WebhookService:
    """Fires webhook events to external systems."""

    def __init__(self) -> None:
        self.settings = get_settings()

    async def fire(
        self,
        event_type: str,
        payload: dict[str, Any],
    ) -> bool:
        """
        Fire a webhook event.
        Currently logs the event; implement actual HTTP POST when WEBHOOK_ENABLED=true.
        """
        if not self.settings.WEBHOOK_ENABLED:
            logger.debug(
                "Webhook disabled — skipping event '%s'",
                event_type,
            )
            return False

        event = {
            "event_type": event_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "payload": payload,
        }

        # TODO: Replace with actual httpx.AsyncClient POST when ready
        logger.info(
            "🔔 WEBHOOK [%s] → %s | Payload keys: %s",
            event_type,
            self.settings.WEBHOOK_URL or "(not configured)",
            list(payload.keys()),
        )

        return True


# ── Singleton ───────────────────────────────────────────────────────────────

_webhook_instance: Optional[WebhookService] = None


def get_webhook_service() -> WebhookService:
    """Return (or create) the singleton webhook service."""
    global _webhook_instance
    if _webhook_instance is None:
        _webhook_instance = WebhookService()
    return _webhook_instance
