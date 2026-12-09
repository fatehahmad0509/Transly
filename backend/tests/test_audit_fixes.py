"""Regression tests for the security-audit fixes."""

import asyncio
from datetime import date
from types import SimpleNamespace

import pytest

from app.exceptions.custom_exceptions import (
    AuthenticationException,
    GeminiServiceException,
    InvalidVideoException,
    UsageLimitExceededException,
)
from app.models.translation import MediaTypeEnum
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services import auth_service as auth_mod
from app.services import translation_service as ts_mod
from app.services.translation_service import TranslationService
from app.utils import video_validator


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

    async def check_and_consume_quota(self, user_id, plan, media_type=MediaTypeEnum.IMAGE):
        if self.limit_hit:
            raise UsageLimitExceededException("limit", {})
        self.consumed += 1
        return SimpleNamespace(date=date(2026, 1, 1))

    async def refund_quota(self, user_id, day, media_type=MediaTypeEnum.IMAGE):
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


def _service(usage, cache, gemini):
    return TranslationService(
        translation_repository=None,
        usage_service=usage,
        gemini_service=gemini,
        cache_service=cache,
    )


_USER = SimpleNamespace(id="u1", plan="FREE")


@pytest.mark.asyncio
async def test_failed_gemini_call_refunds_quota_and_budget(monkeypatch):
    import io

    from PIL import Image

    monkeypatch.setattr(ts_mod.settings, "GLOBAL_DAILY_GEMINI_LIMIT", 10)

    class Boom:
        async def translate_image(self, *a):
            raise GeminiServiceException("down")

    buf = io.BytesIO()
    Image.new("RGB", (20, 20)).save(buf, "PNG")

    class Upload:
        async def read(self):
            return buf.getvalue()

    usage, cache = _FakeUsage(), _FakeCache()
    svc = _service(usage, cache, Boom())
    with pytest.raises(GeminiServiceException):
        await svc.translate_image(_USER, Upload(), "English")
    assert usage.consumed == 1 and usage.refunded == 1
    assert cache.total == 0


@pytest.mark.asyncio
async def test_global_budget_blocks_and_rolls_back(monkeypatch):
    monkeypatch.setattr(ts_mod.settings, "GLOBAL_DAILY_GEMINI_LIMIT", 1)
    usage, cache = _FakeUsage(), _FakeCache()
    svc = _service(usage, cache, gemini=None)

    await svc._reserve(_USER, MediaTypeEnum.IMAGE)  # 1st call fits
    with pytest.raises(UsageLimitExceededException):
        await svc._reserve(_USER, MediaTypeEnum.IMAGE)  # 2nd exceeds
    assert cache.total == 1  # the rejected call was rolled back
    assert usage.refunded == 1


@pytest.mark.asyncio
async def test_global_budget_disabled_by_default():
    assert ts_mod.settings.GLOBAL_DAILY_GEMINI_LIMIT == 0
    cache = _FakeCache()
    await _service(_FakeUsage(), cache, None)._reserve(_USER, MediaTypeEnum.IMAGE)
    assert cache.total == 0


# -------------------------------------------------------------- ffprobe ----


class _HangingProc:
    returncode = None
    killed = False

    async def communicate(self):
        await asyncio.sleep(30)

    def kill(self):
        self.killed = True

    async def wait(self):
        return 0


@pytest.mark.asyncio
async def test_ffprobe_timeout_kills_process(monkeypatch):
    proc = _HangingProc()
    captured = {}

    async def fake_exec(*args, **kwargs):
        captured["args"] = args
        return proc

    monkeypatch.setattr(video_validator.asyncio, "create_subprocess_exec", fake_exec)
    monkeypatch.setattr(video_validator.settings, "FFPROBE_TIMEOUT_SECONDS", 0.1)

    with pytest.raises(InvalidVideoException):
        await video_validator._run_ffprobe("/tmp/x")

    assert proc.killed
    args = list(captured["args"])
    assert args[args.index("-protocol_whitelist") + 1] == "file"


def test_image_dimension_default_is_bounded():
    from app.core.config import Settings

    assert Settings.model_fields["MAX_IMAGE_DIMENSION"].default == 4000
