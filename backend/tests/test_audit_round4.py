"""Regression tests for audit findings BUG-001 (CORS on middleware errors)
and BUG-002 (history cache invalidated before the DB commit)."""

import uuid
from unittest.mock import AsyncMock, MagicMock

import fakeredis
import pytest
from fastapi.testclient import TestClient

from app.middlewares import blocked_user as bu
from app.middlewares import rate_limit as rl
from app.services.translation_service import TranslationService

ORIGIN = "http://localhost:3000"


@pytest.fixture
def client(monkeypatch):
    from app.main import app

    fake = fakeredis.FakeAsyncRedis(decode_responses=True)
    monkeypatch.setattr(rl, "get_redis_client", lambda: fake)
    monkeypatch.setattr(bu, "get_redis_client", lambda: fake)
    return TestClient(app)


def test_429_has_cors_headers(client, monkeypatch):
    monkeypatch.setattr(rl.settings, "RATE_LIMIT_PER_MINUTE", 1)
    headers = {"Origin": ORIGIN}
    client.get("/health", headers=headers)
    res = client.get("/health", headers=headers)
    assert res.status_code == 429
    assert res.headers.get("access-control-allow-origin") == ORIGIN


def test_413_has_cors_headers(client):
    res = client.post(
        "/auth/login",
        content=b"x" * (70 * 1024),
        headers={"Origin": ORIGIN, "Content-Type": "application/json"},
    )
    assert res.status_code == 413
    assert res.headers.get("access-control-allow-origin") == ORIGIN


@pytest.mark.asyncio
async def test_history_cache_invalidated_only_after_commit():
    order = []
    repo = MagicMock()
    repo.delete_all_by_user = AsyncMock(side_effect=lambda *_: order.append("delete"))
    repo.commit = AsyncMock(side_effect=lambda: order.append("commit"))
    cache = MagicMock()
    cache.invalidate_history = AsyncMock(side_effect=lambda *_: order.append("invalidate"))
    svc = TranslationService(repo, MagicMock(), MagicMock(), cache)

    await svc.delete_history(uuid.uuid4())

    assert order == ["delete", "commit", "invalidate"]
