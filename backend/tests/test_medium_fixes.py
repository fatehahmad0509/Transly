"""Regression tests for the cache-race, target_language and cleanup fixes."""

import io
import uuid
from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import fakeredis.aioredis
import pytest
from PIL import Image

from app.schemas.translation import TranslationResult
from app.services.cache_service import CacheService
from app.services.translation_service import TranslationService
from app.services.usage_service import UsageService


@pytest.fixture
def cache():
    return CacheService(fakeredis.aioredis.FakeRedis(decode_responses=True))


@pytest.mark.asyncio
async def test_stale_history_read_before_a_write_is_never_served(cache):
    """Reader captures generation, a write invalidates, reader stores stale data."""
    user = uuid.uuid4()
    stale_gen = await cache.get_history_generation(user)

    # A new translation is committed and the cache invalidated while the
    # reader is still working with its pre-commit DB snapshot.
    await cache.invalidate_history(user)
    await cache.set_history(user, stale_gen, 1, 20, {"items": ["stale"]})

    fresh_gen = await cache.get_history_generation(user)
    assert fresh_gen != stale_gen
    assert await cache.get_history(user, fresh_gen, 1, 20) is None


@pytest.mark.asyncio
async def test_history_cache_hit_without_writes(cache):
    user = uuid.uuid4()
    gen = await cache.get_history_generation(user)
    await cache.set_history(user, gen, 1, 20, {"items": []})
    assert await cache.get_history(user, gen, 1, 20) == {"items": []}


@pytest.mark.asyncio
async def test_invalidate_hides_every_cached_page(cache):
    user = uuid.uuid4()
    gen = await cache.get_history_generation(user)
    await cache.set_history(user, gen, 1, 20, {"p": 1})
    await cache.set_history(user, gen, 2, 20, {"p": 2})
    await cache.invalidate_history(user)
    new_gen = await cache.get_history_generation(user)
    assert await cache.get_history(user, new_gen, 1, 20) is None
    assert await cache.get_history(user, new_gen, 2, 20) is None


@pytest.mark.asyncio
async def test_model_supplied_target_language_is_not_stored():
    """A model reply with a huge target_language must not reach the DB."""
    buf = io.BytesIO()
    Image.new("RGB", (20, 20)).save(buf, "PNG")

    class Upload:
        async def read(self):
            return buf.getvalue()

    class Groq:
        async def translate_image(self, *_):
            return TranslationResult(success=True, target_language="X" * 500)

    stored = {}

    async def create(t):
        stored["target_language"] = t.target_language

    repo = MagicMock()
    repo.create = AsyncMock(side_effect=create)
    repo.commit = AsyncMock()
    usage = MagicMock()
    usage.check_and_consume_quota = AsyncMock(return_value=SimpleNamespace(date=date(2026, 1, 1)))
    cache = MagicMock()
    cache.invalidate_history = AsyncMock()

    svc = TranslationService(repo, usage, Groq(), cache)
    result = await svc.translate_image(SimpleNamespace(id="u", plan="FREE"), Upload(), "german")

    assert stored["target_language"] == "German"
    assert result.target_language == "German"


@pytest.mark.asyncio
async def test_retention_cleanup_runs_only_when_daily_row_is_created():
    repo = MagicMock()
    repo.retention_cutoff = MagicMock(return_value=date(2026, 1, 1))
    repo.delete_older_than = AsyncMock()
    repo.create_usage = AsyncMock(return_value=SimpleNamespace(usage_count=0))
    repo.increment_usage = AsyncMock(side_effect=lambda u: u)
    repo.commit = AsyncMock()
    svc = UsageService(repo)

    # Existing row for today: no cleanup.
    repo.get_today_usage = AsyncMock(return_value=SimpleNamespace(usage_count=1))
    await svc.check_and_consume_quota(uuid.uuid4(), "DEVELOPER")
    repo.delete_older_than.assert_not_awaited()

    # First request of the day: row is created, cleanup runs once.
    repo.get_today_usage = AsyncMock(return_value=None)
    await svc.check_and_consume_quota(uuid.uuid4(), "DEVELOPER")
    repo.delete_older_than.assert_awaited_once()


def test_daily_usage_date_index_is_declared():
    from app.models.daily_usage import DailyUsage

    assert "ix_daily_usages_date" in {i.name for i in DailyUsage.__table__.indexes}
