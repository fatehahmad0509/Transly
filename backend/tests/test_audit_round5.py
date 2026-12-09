"""Regression tests for the round-5 audit (BUG-003)."""

from fastapi.testclient import TestClient

from app.main import app


def _client(monkeypatch):
    import fakeredis.aioredis as fr

    import app.middlewares.blocked_user as bu
    import app.middlewares.rate_limit as rl

    redis = fr.FakeRedis(decode_responses=True)
    monkeypatch.setattr(rl, "get_redis_client", lambda: redis)
    monkeypatch.setattr(bu, "get_redis_client", lambda: redis)
    return TestClient(app, raise_server_exceptions=False)


def test_custom_validator_failure_returns_422_not_500(monkeypatch):
    resp = _client(monkeypatch).post(
        "/auth/register",
        json={"full_name": "Test User", "username": "bad name!", "email": "a@b.com", "password": "secretpass1"},
    )
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"


def test_validation_errors_do_not_echo_submitted_input(monkeypatch):
    resp = _client(monkeypatch).post(
        "/auth/register",
        json={"full_name": "Test User", "username": "okname", "email": "a@b.com", "password": "short"},
    )
    assert resp.status_code == 422
    assert "short" not in resp.text.replace("too_short", "").replace("String should have", "")
    for err in resp.json()["error"]["details"]["errors"]:
        assert set(err) == {"type", "loc", "msg"}
