"""Regression tests for the second audit round (autonomus-code-auditor)."""

import asyncio
import uuid

import fakeredis.aioredis
import jwt as pyjwt
import pytest
from sqlalchemy.exc import IntegrityError

from app.core.config import settings
from app.core.security import hash_password, verify_password
from app.exceptions.custom_exceptions import AuthenticationException, ConflictException
from app.schemas.auth import RegisterRequest
from app.services import auth_service as auth_mod
from app.services.cache_service import CacheService
from app.utils.jwt import create_refresh_token, decode_token


def test_long_password_hashes_and_verifies():
    # >72 bytes used to raise ValueError with bcrypt>=5 (HTTP 500 on register)
    pw = "p" * 120
    assert verify_password(pw, hash_password(pw))
    assert not verify_password("wrong", hash_password(pw))


def test_decode_token_requires_exp_and_type():
    forged = pyjwt.encode({"sub": "x"}, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    with pytest.raises(pyjwt.PyJWTError):
        decode_token(forged)


@pytest.mark.asyncio
async def test_refresh_token_can_only_be_redeemed_once_under_concurrency():
    redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    cache = CacheService(redis)
    uid = uuid.uuid4()
    token, jti, _ = create_refresh_token(str(uid))
    await cache.store_refresh_token(jti, uid, 60)

    class _Repo:
        async def get_by_id(self, user_id):
            return type("U", (), {"id": user_id, "is_blocked": False})()

    svc = auth_mod.AuthService(_Repo(), cache)
    results = await asyncio.gather(
        svc.refresh(token), svc.refresh(token), return_exceptions=True
    )
    ok = [r for r in results if not isinstance(r, Exception)]
    failed = [r for r in results if isinstance(r, AuthenticationException)]
    assert len(ok) == 1 and len(failed) == 1


@pytest.mark.asyncio
async def test_register_race_returns_conflict_not_500():
    class _Repo:
        async def get_by_email(self, e):
            return None

        async def get_by_username(self, u):
            return None

        async def create(self, user):
            raise IntegrityError("insert", {}, Exception("duplicate key"))

    svc = auth_mod.AuthService(_Repo(), cache_service=None)
    with pytest.raises(ConflictException):
        await svc.register(
            RegisterRequest(
                full_name="Test User", username="tester",
                email="a@example.com", password="password123",
            )
        )
