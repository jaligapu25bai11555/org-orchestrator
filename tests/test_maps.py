"""
Tests for MAP ingestion API.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_ingest_map_success(client: AsyncClient):
    """Test successful MAP ingestion creates a routed task."""
    payload = {
        "title": "Enable MFA for all employees",
        "category": "cybersecurity",
        "priority": "high",
        "deadline_days": 30,
        "source": "RBI Circular",
        "description": "All employees must use MFA",
    }
    response = await client.post("/maps/ingest", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["status"] == "assigned"
    assert data["department"] == "IT Security"
    assert data["assigned_manager"] == "Arjun Mehta"


@pytest.mark.asyncio
async def test_ingest_map_unknown_category(client: AsyncClient):
    """Test MAP with unknown category gets assigned to default department."""
    payload = {
        "title": "Unknown compliance task",
        "category": "unknown_category",
        "priority": "medium",
        "deadline_days": 14,
        "source": "Internal",
        "description": "Test task",
    }
    response = await client.post("/maps/ingest", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["department"] == "Compliance Team"  # default fallback


@pytest.mark.asyncio
async def test_ingest_map_invalid_priority(client: AsyncClient):
    """Test MAP with invalid priority returns 422."""
    payload = {
        "title": "Bad priority",
        "category": "cybersecurity",
        "priority": "super_extreme",
        "deadline_days": 10,
        "source": "Test",
        "description": "Bad",
    }
    response = await client.post("/maps/ingest", json=payload)
    assert response.status_code == 422
