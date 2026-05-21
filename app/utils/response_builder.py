"""
Response Builder Utility — Wraps all API responses in a consistent envelope.
Ensures every endpoint returns structured JSON suitable for dashboard consumption.
"""

from typing import Any, Optional
from datetime import datetime, timezone


def success(
    data: Any,
    message: str = "Success",
    meta: Optional[dict] = None,
) -> dict:
    """
    Standard success envelope.

    Example output:
    {
        "success": true,
        "message": "Task created",
        "timestamp": "2024-01-15T10:30:00Z",
        "data": { ... },
        "meta": { ... }   // optional pagination / extra context
    }
    """
    response = {
        "success":   True,
        "message":   message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data":      data,
    }
    if meta:
        response["meta"] = meta
    return response


def error(
    message: str,
    code:    int = 400,
    detail:  Optional[Any] = None,
) -> dict:
    """
    Standard error envelope.

    Example output:
    {
        "success": false,
        "error": "Task not found",
        "code": 404,
        "timestamp": "2024-01-15T10:30:00Z"
    }
    """
    response: dict[str, Any] = {
        "success":   False,
        "error":     message,
        "code":      code,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    if detail is not None:
        response["detail"] = detail
    return response
