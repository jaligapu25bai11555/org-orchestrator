"""
Tests for health and metrics endpoints.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    """Test health endpoint returns healthy status."""
    resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_metrics(client: AsyncClient):
    """Test metrics endpoint returns task counts."""
    resp = await client.get("/metrics")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_tasks" in data
    assert "by_status" in data
