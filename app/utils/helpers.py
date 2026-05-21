"""
Miscellaneous utility functions.
"""

from datetime import datetime, timezone


def utcnow() -> datetime:
    """Return the current UTC time as a timezone-aware datetime."""
    return datetime.now(timezone.utc)


def format_duration(days: int) -> str:
    """Human-readable duration string."""
    if days == 1:
        return "1 day"
    if days < 7:
        return f"{days} days"
    weeks = days // 7
    remaining = days % 7
    if remaining == 0:
        return f"{weeks} week{'s' if weeks > 1 else ''}"
    return f"{weeks} week{'s' if weeks > 1 else ''} and {remaining} day{'s' if remaining > 1 else ''}"


def sanitize_category(raw: str) -> str:
    """Normalize a category string for routing lookup."""
    return raw.strip().lower().replace(" ", "_").replace("-", "_")
