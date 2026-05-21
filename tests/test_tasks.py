"""
Tests for task lifecycle APIs.
"""

import pytest
from httpx import AsyncClient


async def _create_task(client: AsyncClient) -> dict:
    """Helper: create a task via MAP ingestion."""
    payload = {
        "title": "Test Task",
        "category": "cybersecurity",
        "priority": "high",
        "deadline_days": 30,
        "source": "Test",
        "description": "Test",
    }
    resp = await client.post("/maps/ingest", json=payload)
    return resp.json()


@pytest.mark.asyncio
async def test_get_task(client: AsyncClient):
    """Test retrieving a single task by ID."""
    task = await _create_task(client)
    resp = await client.get(f"/tasks/{task['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == task["id"]


@pytest.mark.asyncio
async def test_start_task(client: AsyncClient):
    """Test transitioning task to in_progress."""
    task = await _create_task(client)
    resp = await client.post(f"/tasks/{task['id']}/start")
    assert resp.status_code == 200
    assert resp.json()["status"] == "in_progress"


@pytest.mark.asyncio
async def test_complete_task(client: AsyncClient):
    """Test completing a task (sends to pending_validation)."""
    task = await _create_task(client)
    await client.post(f"/tasks/{task['id']}/start")
    resp = await client.post(f"/tasks/{task['id']}/complete")
    assert resp.status_code == 200
    assert resp.json()["status"] == "pending_validation"


@pytest.mark.asyncio
async def test_list_tasks(client: AsyncClient):
    """Test listing all tasks."""
    await _create_task(client)
    await _create_task(client)
    resp = await client.get("/tasks")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["tasks"]) >= 2


@pytest.mark.asyncio
async def test_validation_result_pass(client: AsyncClient):
    """Test submitting a passing validation result."""
    task = await _create_task(client)
    await client.post(f"/tasks/{task['id']}/start")
    await client.post(f"/tasks/{task['id']}/complete")
    resp = await client.post(
        f"/tasks/{task['id']}/validation-result",
        json={"result": "passed", "details": "100% compliance achieved"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "verified"


@pytest.mark.asyncio
async def test_validation_result_fail(client: AsyncClient):
    """Test submitting a failed validation triggers escalation."""
    task = await _create_task(client)
    await client.post(f"/tasks/{task['id']}/start")
    await client.post(f"/tasks/{task['id']}/complete")
    resp = await client.post(
        f"/tasks/{task['id']}/validation-result",
        json={"result": "failed", "details": "MFA only enabled for 62% users"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "failed_audit"
