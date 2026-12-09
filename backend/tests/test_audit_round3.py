"""Audit round 3 regression tests."""
import uuid

import fakeredis.aioredis
import pytest

from app.exceptions.custom_exceptions import AuthenticationException
from app.services.auth_service import AuthService
from app.services.cache_service import CacheService
from app.utils.jwt import create_access_token, create_refresh_token


@pytest.mark.asyncio
async def test_logout_revokes_refresh_token():
    cache = CacheService(fakeredis.aioredis.FakeRedis(decode_responses=True))
    uid = uuid.uuid4()
    token, jti, _ = create_refresh_token(str(uid))
    await cache.store_refresh_token(jti, uid, 60)
    svc = AuthService(None, cache)
    await svc.logout(token)
    assert await cache.get_refresh_token_owner(jti) is None
    with pytest.raises(AuthenticationException):
        await svc.refresh(token)


@pytest.mark.asyncio
async def test_logout_ignores_garbage_and_access_tokens():
    cache = CacheService(fakeredis.aioredis.FakeRedis(decode_responses=True))
    svc = AuthService(None, cache)
    await svc.logout("not-a-jwt")
    await svc.logout(create_access_token(str(uuid.uuid4())))
