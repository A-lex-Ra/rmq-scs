# tests/test_tasks_api.py
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_task():
    async with AsyncClient(base_url="http://127.0.0.1:8000") as client:
        response = await client.post(
            "/tasks",
            json={"payload": "hello world"},
        )

    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    assert isinstance(data["task_id"], str)
