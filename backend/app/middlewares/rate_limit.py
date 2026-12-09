"""
Rate limiting middleware.

A fixed-window rate limiter backed by Redis.

- Authenticated requests are keyed by the user id taken from a *verified*
  JWT. The identifier is never derived from unverified client input: an
  invalid/forged Authorization header falls back to the client IP, so it
  cannot be used to get a fresh bucket on every request.
- Everything else is keyed by client IP. Behind a reverse proxy set
  TRUSTED_PROXY_HOPS (see core.config); X-Forwarded-For is never trusted
  blindly because clients can send any value in it.
- Credential endpoints (login/register/refresh) additionally get a much
  stricter per-IP limit to slow down password brute forcing and spam
  signups.
"""

import time

import jwt as pyjwt
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.constants.errors import ErrorCode
from app.core.config import settings
from app.database.redis import get_redis_client
from app.utils.jwt import decode_token

_AUTH_PATHS = {"/auth/login", "/auth/register", "/auth/refresh", "/auth/logout"}


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        redis = get_redis_client()
        window = int(time.time() // 60)

        limits: list[tuple[str, int]] = [
            (self._resolve_identifier(request), settings.RATE_LIMIT_PER_MINUTE)
        ]
        if request.url.path in _AUTH_PATHS and request.method == "POST":
            limits.append(
                (f"auth:{self._client_ip(request)}", settings.AUTH_RATE_LIMIT_PER_MINUTE)
            )

        for identifier, limit in limits:
            key = f"rate_limit:{identifier}:{window}"
            # INCR and EXPIRE in one round trip so a key can never be left
            # without a TTL if the process dies between the two commands.
            async with redis.pipeline(transaction=True) as pipe:
                pipe.incr(key)
                pipe.expire(key, 120)
                current, _ = await pipe.execute()

            if current > limit:
                return JSONResponse(
                    status_code=429,
                    headers={"Retry-After": str(60 - int(time.time()) % 60)},
                    content={
                        "success": False,
                        "message": "Too many requests. Please try again later.",
                        "error": {"code": ErrorCode.RATE_LIMIT_EXCEEDED, "details": None},
                    },
                )

        return await call_next(request)

    @staticmethod
    def _client_ip(request: Request) -> str:
        hops = settings.TRUSTED_PROXY_HOPS
        if hops > 0:
            forwarded = [
                part.strip()
                for part in request.headers.get("X-Forwarded-For", "").split(",")
                if part.strip()
            ]
            # Count from the right: only entries appended by our own trusted
            # proxies can be believed. Anything to their left is whatever the
            # client chose to send.
            if len(forwarded) >= hops:
                return forwarded[-hops]
        client = request.client
        return client.host if client else "unknown"

    @classmethod
    def _resolve_identifier(cls, request: Request) -> str:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            try:
                payload = decode_token(auth_header.removeprefix("Bearer ").strip())
            except pyjwt.PyJWTError:
                payload = None
            sub = payload.get("sub") if payload else None
            if sub:
                return f"user:{sub}"
        return f"ip:{cls._client_ip(request)}"
