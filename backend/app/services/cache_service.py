"""
Cache service.

Wraps every Redis interaction used by the application:
- Translation history caching (24h TTL, invalidated on write/delete).
- Blocked-user flag caching (used by the blocked-user middleware fast path).
- Refresh token tracking (enables refresh token rotation and revocation).
"""

import json
import uuid

from redis.asyncio import Redis

HISTORY_CACHE_TTL_SECONDS = 60 * 60 * 24  # 24 hours
# Must be longer than HISTORY_CACHE_TTL_SECONDS (see set_history).
_HISTORY_GENERATION_TTL_SECONDS = HISTORY_CACHE_TTL_SECONDS * 2


class CacheService:
    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    # ------------------------------------------------------------------
    # Translation history cache
    # ------------------------------------------------------------------

    # Every cached page is keyed with the user's current "generation".
    # Invalidating bumps the generation, so pages cached before the bump can
    # never be read again. A reader captures the generation BEFORE it queries
    # the database and stores its result under that same generation: if a
    # write (and therefore a bump) happens in between, the stale page lands
    # under an old generation and is simply never served.

    @staticmethod
    def _history_key(user_id: uuid.UUID, generation: str, page: int, page_size: int) -> str:
        return f"history:{user_id}:{generation}:{page}:{page_size}"

    @staticmethod
    def _history_generation_key(user_id: uuid.UUID) -> str:
        return f"history_gen:{user_id}"

    async def get_history_generation(self, user_id: uuid.UUID) -> str:
        value = await self._redis.get(self._history_generation_key(user_id))
        return value if value is not None else "0"

    async def get_history(
        self, user_id: uuid.UUID, generation: str, page: int, page_size: int
    ) -> dict | None:
        cached = await self._redis.get(self._history_key(user_id, generation, page, page_size))
        return json.loads(cached) if cached is not None else None

    async def set_history(
        self, user_id: uuid.UUID, generation: str, page: int, page_size: int, payload: dict
    ) -> None:
        key = self._history_key(user_id, generation, page, page_size)
        async with self._redis.pipeline(transaction=True) as pipe:
            pipe.set(key, json.dumps(payload, default=str), ex=HISTORY_CACHE_TTL_SECONDS)
            # The generation counter must outlive every page cached under it
            # (otherwise it could restart at 0 and revive an old page).
            pipe.expire(
                self._history_generation_key(user_id), _HISTORY_GENERATION_TTL_SECONDS
            )
            await pipe.execute()

    async def invalidate_history(self, user_id: uuid.UUID) -> None:
        key = self._history_generation_key(user_id)
        async with self._redis.pipeline(transaction=True) as pipe:
            pipe.incr(key)
            pipe.expire(key, _HISTORY_GENERATION_TTL_SECONDS)
            await pipe.execute()

    # ------------------------------------------------------------------
    # Global daily budget of paid model calls
    # ------------------------------------------------------------------

    async def consume_global_budget(self, day: str) -> int:
        """Atomically count one model call for `day`; returns the new total."""
        key = f"ai_budget:{day}"
        async with self._redis.pipeline(transaction=True) as pipe:
            pipe.incr(key)
            pipe.expire(key, 60 * 60 * 48)
            total, _ = await pipe.execute()
        return int(total)

    async def release_global_budget(self, day: str) -> None:
        await self._redis.decr(f"ai_budget:{day}")

    # ------------------------------------------------------------------
    # Blocked-user flag (used by middlewares.blocked_user)
    # ------------------------------------------------------------------

    async def mark_user_blocked(self, user_id: uuid.UUID, ttl_seconds: int = 300) -> None:
        await self._redis.set(f"blocked_user:{user_id}", "1", ex=ttl_seconds)

    async def unmark_user_blocked(self, user_id: uuid.UUID) -> None:
        await self._redis.delete(f"blocked_user:{user_id}")

    # ------------------------------------------------------------------
    # Refresh token tracking (rotation / revocation)
    # ------------------------------------------------------------------

    async def store_refresh_token(self, jti: str, user_id: uuid.UUID, ttl_seconds: int) -> None:
        await self._redis.set(f"refresh_token:{jti}", str(user_id), ex=ttl_seconds)

    async def get_refresh_token_owner(self, jti: str) -> str | None:
        """Read-only lookup (no consumption); kept for tests and diagnostics."""
        return await self._redis.get(f"refresh_token:{jti}")

    async def consume_refresh_token(self, jti: str) -> str | None:
        """Atomically fetch AND delete the token (GETDEL). Only one of several
        concurrent refresh calls can get the owner back, so a refresh token
        can never be redeemed twice."""
        return await self._redis.getdel(f"refresh_token:{jti}")

    async def revoke_refresh_token(self, jti: str) -> None:
        await self._redis.delete(f"refresh_token:{jti}")
