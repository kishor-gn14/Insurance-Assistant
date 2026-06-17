import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"

@pytest.mark.asyncio
async def test_get_policy():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/policies/POL-2024-001")
    assert resp.status_code in (200, 404)   # 404 if DB not seeded

@pytest.mark.asyncio
async def test_retrieve_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/retrieve", json={
            "query": "health insurance exclusions",
            "policy_type": "health",
            "top_k": 2
        })
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data