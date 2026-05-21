"""
Simulated Notification Service.
Logs notifications instead of sending real emails/SMS.
Can be replaced with actual integrations (SendGrid, Twilio, etc.).
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

logger = logging.getLogger("org_orchestrator.notifications")


@dataclass
class NotificationRecord:
    """A recorded notification (for demo/testing)."""

    recipient: str
    subject: str
    body: str
    channel: str = "email"  # email | sms | slack
    sent_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class NotificationService:
    """Simulated notification service — logs all notifications and stores in memory."""

    def __init__(self) -> None:
        self._history: list[NotificationRecord] = []

    def send(
        self,
        recipient: str,
        subject: str,
        body: str,
        channel: str = "email",
    ) -> NotificationRecord:
        """Simulate sending a notification. Logs it and stores in memory."""
        record = NotificationRecord(
            recipient=recipient,
            subject=subject,
            body=body,
            channel=channel,
        )
        self._history.append(record)

        logger.info(
            "📧 NOTIFICATION [%s] → %s | Subject: %s",
            channel.upper(),
            recipient,
            subject,
        )
        logger.debug("   Body: %s", body)

        return record

    @property
    def history(self) -> list[NotificationRecord]:
        """Return all sent notifications (useful for demo dashboards)."""
        return self._history.copy()

    def clear_history(self) -> None:
        """Clear notification history."""
        self._history.clear()


# ── Singleton ───────────────────────────────────────────────────────────────

_notification_instance: Optional[NotificationService] = None


def get_notification_service() -> NotificationService:
    """Return (or create) the singleton notification service."""
    global _notification_instance
    if _notification_instance is None:
        _notification_instance = NotificationService()
    return _notification_instance
