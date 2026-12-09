"""
Application configuration.

All configuration values are loaded from environment variables (or a local
.env file during development). Nothing is hardcoded so the same image can
be deployed to any environment simply by changing environment variables.
"""

import json
from functools import lru_cache
from typing import Annotated
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # General
    APP_NAME: str = "Transly"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str

    @field_validator("DATABASE_URL")
    @classmethod
    def _normalize_for_asyncpg(cls, v: str) -> str:
        # Managed Postgres providers (Render, Neon, Heroku, etc.) hand out
        # plain postgres:// / postgresql:// URLs, sometimes with libpq-style
        # query params (sslmode, channel_binding) that asyncpg's connect()
        # does not accept as keyword arguments. Normalize both so the same
        # URL works regardless of provider.
        scheme, netloc, path, query, fragment = urlsplit(v)
        if scheme in ("postgres", "postgresql"):
            scheme = "postgresql+asyncpg"

        params = dict(parse_qsl(query, keep_blank_values=True))
        # asyncpg's `ssl` kwarg accepts the same mode strings libpq uses
        # (disable/allow/prefer/require/verify-ca/verify-full), so translate
        # sslmode -> ssl. channel_binding has no asyncpg equivalent and is
        # safe to drop since asyncpg negotiates SCRAM channel binding
        # automatically over an SSL connection.
        if "sslmode" in params:
            params.setdefault("ssl", params.pop("sslmode"))
        params.pop("channel_binding", None)

        query = urlencode(params)
        return urlunsplit((scheme, netloc, path, query, fragment))

    # Convenience flag for local/dev bootstrap only. Real schema changes are
    # managed manually by the team (no Alembic), this only creates tables
    # that do not exist yet - it never alters existing ones.
    AUTO_CREATE_TABLES: bool = True

    # Redis
    REDIS_URL: str

    # JWT
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"

    @field_validator("JWT_SECRET")
    @classmethod
    def _jwt_secret_strong_enough(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("JWT_SECRET must be at least 32 characters long")
        return v
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # Groq (OpenAI-compatible API). GROQ_MODEL must be a vision-capable model.
    GROQ_API_KEY: str
    GROQ_MODEL: str = "qwen/qwen3.6-27b"
    GROQ_TIMEOUT_SECONDS: int = 60

    # Uploads
    MAX_UPLOAD_SIZE_MB: int = 10
    # 4000x4000 = 16MP -> at most ~64MB decoded RGBA per image.
    MAX_IMAGE_DIMENSION: int = 4000
    # Max images decoded at the same time per process
    # (bounds memory and CPU no matter how many requests arrive).
    MAX_CONCURRENT_IMAGE_DECODES: int = 2
    # Global cap on model API calls per UTC day across all users
    # (protects the bill from mass account creation). 0 = disabled.
    GLOBAL_DAILY_AI_LIMIT: int = 0

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    # Much stricter per-IP limit for login/register/refresh (brute force).
    AUTH_RATE_LIMIT_PER_MINUTE: int = 10
    # Number of trusted reverse proxies in front of the app (e.g. 1 on
    # Render). 0 = no proxy: the socket peer address is used and
    # X-Forwarded-For is ignored entirely. With N > 0 the client IP is the
    # N-th entry counted from the RIGHT of X-Forwarded-For, because each
    # trusted proxy appends the address it saw; entries further left are
    # client-controlled and can be spoofed.
    TRUSTED_PROXY_HOPS: int = 0

    # CORS: set CORS_ORIGINS to the exact frontend origin(s), e.g.
    # https://transly.example.com. Accepts a comma-separated list or a JSON
    # array. The default only allows the local dev frontend; a wildcard is
    # intentionally not the default.
    CORS_ORIGINS: Annotated[list[str], NoDecode] = ["http://localhost:3000"]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def _parse_cors_origins(cls, v):
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("["):
                return json.loads(v)
            return [o.strip().rstrip("/") for o in v.split(",") if o.strip()]
        return v


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance, loaded once per process."""
    return Settings()


settings = get_settings()
