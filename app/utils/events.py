"""
Simple in-process event bus for decoupled event handling.
Allows services to publish events without tight coupling to consumers.
"""

import logging
from collections import defaultdict
from typing import Any, Callable, Coroutine

logger = logging.getLogger("org_orchestrator.events")

# Type alias for async event handlers
EventHandler = Callable[..., Coroutine[Any, Any, None]]


class EventBus:
    """Simple publish/subscribe event bus for in-process async events."""

    def __init__(self) -> None:
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        """Register a handler for an event type."""
        self._handlers[event_type].append(handler)
        logger.debug("Subscribed handler %s to event '%s'", handler.__name__, event_type)

    async def publish(self, event_type: str, **kwargs: Any) -> None:
        """Publish an event, calling all registered handlers."""
        handlers = self._handlers.get(event_type, [])
        logger.debug("Publishing event '%s' to %d handler(s)", event_type, len(handlers))

        for handler in handlers:
            try:
                await handler(**kwargs)
            except Exception as exc:
                logger.error(
                    "Error in event handler %s for '%s': %s",
                    handler.__name__,
                    event_type,
                    exc,
                    exc_info=True,
                )


# ── Global event bus instance ───────────────────────────────────────────────

event_bus = EventBus()
