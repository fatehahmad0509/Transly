"""Regression tests for the security-audit fixes."""

import asyncio
from datetime import date
from types import SimpleNamespace

import pytest

from app.exceptions.custom_exceptions import (
    AuthenticationException,
    AIServiceException,
    UsageLimitExceededException,
)

from app.schemas.auth import LoginRequest, RegisterRequest
from app.services import auth_service as auth_mod
from app.services import translation_service as ts_mod
from app.services.translation_service import TranslationService


# ---------------------------------------------------------------- auth ----


class _FakeUserRepo:
    def __init__(self, user=None):
        self.user = user
        self.created = None

    async def get_by_email(self, email):
        return self.user

    async def get_by_username(self, username):
        return None

    async def create(self, user):
        self.created = user
        return user


@pytest.mark.asyncio
async def test_login_unknown_email_still_runs_bcrypt(monkeypatch):
    calls = []
    monkeypatch.setattr(
        auth_mod, "verify_password", lambda p, h: calls.append(h) or False
    )
    svc = auth_mod.AuthService(_FakeUserRepo(None), cache_service=None)
    with pytest.raises(AuthenticationException):
        await svc.login(LoginRequest(email="nobody@example.com", password="x"))
    assert calls == [auth_mod._DUMMY_HASH]


@pytest.mark.asyncio
async def test_register_lowercases_email():
    repo = _FakeUserRepo(None)
    svc = auth_mod.AuthService(repo, cache_service=None)
    await svc.register(
        RegisterRequest(
            full_name="Test User",
            username="tester",
            email="Mixed.Case@Example.com",
            password="correct-horse-battery",
        )
    )
    assert repo.created.email == "mixed.case@example.com"


# ------------------------------------------------------ quota / budget ----


class _FakeUsage:
    def __init__(self, limit_hit=False):
        self.consumed = 0
        self.refunded = 0
        self.limit_hit = limit_hit

    async def check_and_consume_quota(self, user_id, plan):
        if self.limit_hit:
            raise UsageLimitExceededException("limit", {})
        self.consumed += 1
        return SimpleNamespace(date=date(2026, 1, 1))

    async def refund_quota(self, user_id, day):
        self.refunded += 1


class _FakeCache:
    def __init__(self):
        self.total = 0

    async def consume_global_budget(self, day):
        self.total += 1
        return self.total

    async def release_global_budget(self, day):
        self.total -= 1

    async def invalidate_history(self, user_id):
        pass


def _service(usage, cache, groq):
    return TranslationService(
        translation_repository=None,
        usage_service=usage,
        groq_service=groq,
        cache_service=cache,
    )


_USER = SimpleNamespace(id="u1", plan="FREE")


@pytest.mark.asyncio
async def test_failed_model_call_refunds_quota_and_budget(monkeypatch):
    import io

    from PIL import Image

    monkeypatch.setattr(ts_mod.settings, "GLOBAL_DAILY_AI_LIMIT", 10)

    class Boom:
        async def translate_image(self, *a):
            raise AIServiceException("down")

    buf = io.BytesIO()
    Image.new("RGB", (20, 20)).save(buf, "PNG")

    class Upload:
        async def read(self):
            return buf.getvalue()

    usage, cache = _FakeUsage(), _FakeCache()
    svc = _service(usage, cache, Boom())
    with pytest.raises(AIServiceException):
        await svc.translate_image(_USER, Upload(), "English")
    assert usage.consumed == 1 and usage.refunded == 1
    assert cache.total == 0


@pytest.mark.asyncio
async def test_global_budget_blocks_and_rolls_back(monkeypatch):
    monkeypatch.setattr(ts_mod.settings, "GLOBAL_DAILY_AI_LIMIT", 1)
    usage, cache = _FakeUsage(), _FakeCache()
    svc = _service(usage, cache, groq=None)

    await svc._reserve(_USER)  # 1st call fits
    with pytest.raises(UsageLimitExceededException):
        await svc._reserve(_USER)  # 2nd exceeds
    assert cache.total == 1  # the rejected call was rolled back
    assert usage.refunded == 1


@pytest.mark.asyncio
async def test_global_budget_disabled_by_default():
    assert ts_mod.settings.GLOBAL_DAILY_AI_LIMIT == 0
    cache = _FakeCache()
    await _service(_FakeUsage(), cache, None)._reserve(_USER)
    assert cache.total == 0



def test_image_dimension_default_is_bounded():
    from app.core.config import Settings

    assert Settings.model_fields["MAX_IMAGE_DIMENSION"].default == 4000
