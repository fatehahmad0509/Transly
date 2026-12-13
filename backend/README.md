# Transly - Backend

Transly lets users snap a photo or pick an image from their gallery
and get every piece of text inside it detected and translated, powered by
a Groq-hosted vision model. This folder contains the backend API; the
Next.js web client lives in [`../frontend`](../frontend), and deployment is
covered in the [root README](../README.md#deployment-render).

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Folder Structure](#folder-structure)
- [Tech Stack](#tech-stack)
- [Installation](#installation)
- [Environment Variables](#environment-variables)
- [Running with Docker](#running-with-docker)
- [Deploying](#deploying)
- [Database Setup](#database-setup)
- [Database Index Strategy](#database-index-strategy)
- [Authentication Flow](#authentication-flow)
- [Redis Caching](#redis-caching)
- [API Reference](#api-reference)
- [Plans & Quotas](#plans--quotas)

## Features

- Register / login with email + password, JWT access + refresh tokens.
- Upload an image, get all text in it detected and translated via a Groq vision model.
- Per-plan daily translation quotas (FREE / PLUS / DEVELOPER), enforced server-side.
- Paginated translation history, cached in Redis.
- Blocked-user enforcement on every authenticated request.
- Redis-backed rate limiting.

## Architecture

The codebase follows a strict layered architecture:

```
Router  ->  Service  ->  Repository  ->  Database
```

- **Routers** only parse the HTTP request, call a service, and return a
  standard response. They contain no business logic.
- **Services** hold all business logic (quota checks, token issuance, the model
  orchestration, cache invalidation, etc.) and depend on repositories and
  other services, never on the database directly.
- **Repositories** are the only layer that issues SQLAlchemy queries.
- Dependencies are wired through FastAPI's `Depends()`, so every layer is
  constructed with its dependencies injected rather than importing globals.

This keeps the code testable (each layer can be mocked in isolation),
readable, and easy to extend without touching unrelated files.

## Folder Structure

```
app/
  main.py                   FastAPI app factory, middleware, routers, lifespan

  core/
    config.py               Environment-driven settings
    security.py             Password hashing (bcrypt)
    logging.py               Logging configuration

  database/
    session.py               Async engine + session factory
    base.py                   Declarative base, registers all models
    redis.py                  Redis connection pool / client factory

  models/
    user.py                  User + PlanEnum
    translation.py           Translation
    daily_usage.py            DailyUsage

  schemas/
    auth.py                   Register/login/refresh/token schemas
    user.py                    UserResponse
    translation.py             Model result + history schemas
    common.py                  StandardResponse, PaginationMeta

  routers/
    auth.py                    /auth/*
    users.py                   /users/*
    translations.py            /translate/image, /translations/history

  repositories/
    user_repository.py
    translation_repository.py
    usage_repository.py

  services/
    auth_service.py            Registration, login, refresh rotation
    translation_service.py     Orchestrates the whole translate-image flow
    groq_service.py            The ONLY place that calls the Groq API
    usage_service.py           Quota enforcement + retention cleanup
    cache_service.py           All Redis reads/writes

  dependencies/
    auth.py                    get_current_user / get_current_active_user
    database.py                get_db / get_redis

  middlewares/
    blocked_user.py             Fast-path blocked-user rejection
    rate_limit.py                Redis-backed rate limiter
    request_size_limit.py        Rejects oversized request bodies early

  utils/
    image_validator.py           Pillow-based image validation
    jwt.py                        JWT encode/decode

  constants/
    plans.py                     Plan daily limits, retention window
    languages.py                 Allowed target languages (prompt-injection guard)
    errors.py                    Machine-readable error codes

  exceptions/
    custom_exceptions.py         AppException hierarchy
    handlers.py                   Global handlers -> standard error shape
```

## Tech Stack

Python 3.13 - FastAPI - Uvicorn - SQLAlchemy (async) - PostgreSQL (asyncpg) -
Redis - JWT (PyJWT) - Pydantic v2 - Pillow - Groq API - Docker.

> **Note on migrations:** Alembic is intentionally **not** used. Only
> SQLAlchemy models are provided; schema migrations are managed manually.
> As a local/first-run convenience, the app will create any tables that do
> not exist yet on startup (`AUTO_CREATE_TABLES=True`) - it never alters
> existing tables, so it is safe to disable once you manage the schema
> yourself.

## Installation

```bash
git clone https://github.com/fatehahmad0509/Transly.git
cd Transly/backend
cp .env.example .env
```

Edit `.env` and replace every `CHANGE_ME`:

- `JWT_SECRET` — **at least 32 characters**, otherwise the app refuses to
  start (`python -c "import secrets; print(secrets.token_urlsafe(48))"`).
- `GROQ_API_KEY` — your Groq API key.
- `POSTGRES_PASSWORD` **and** the password inside `DATABASE_URL` — same
  value. Docker Compose refuses to start without `POSTGRES_PASSWORD`.

### Run locally (without Docker)

`.env.example` uses the Docker Compose hostnames (`postgres`, `redis`).
For a local run, switch them to `localhost`:

```
DATABASE_URL=postgresql://transly:<password>@localhost:5432/transly
REDIS_URL=redis://localhost:6379/0
```

Then:

```bash
python3.13 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Make sure PostgreSQL and Redis are running, then:
uvicorn app.main:app --reload
```

### Tests

```bash
pip install -r requirements-dev.txt   # pytest, pytest-asyncio, fakeredis
pytest
```

The API will be available at `http://localhost:8000`, with interactive docs
at `http://localhost:8000/docs`.

## Environment Variables

| Variable                      | Description                                         | Default              |
|--------------------------------|------------------------------------------------------|-----------------------|
| `DATABASE_URL`                 | Async Postgres connection string (`asyncpg` driver)   | -                     |
| `REDIS_URL`                    | Redis connection string                               | -                     |
| `JWT_SECRET`                   | Secret used to sign JWTs                              | -                     |
| `JWT_ALGORITHM`                | JWT signing algorithm                                 | `HS256`               |
| `ACCESS_TOKEN_EXPIRE_MINUTES`  | Access token lifetime                                 | `30`                  |
| `REFRESH_TOKEN_EXPIRE_DAYS`    | Refresh token lifetime                                | `30`                  |
| `GROQ_API_KEY`                 | Groq API key                                          | -                     |
| `GROQ_MODEL`                   | Vision-capable Groq model used for translation        | `qwen/qwen3.6-27b`    |
| `MAX_UPLOAD_SIZE_MB`           | Max accepted image size                               | `10`                  |
| `MAX_IMAGE_DIMENSION`          | Max accepted width/height in pixels                   | `4000`                |
| `RATE_LIMIT_PER_MINUTE`        | Requests allowed per identifier per minute            | `60`                  |
| `AUTO_CREATE_TABLES`           | Create missing tables on startup (dev convenience)    | `True`                |
| `GROQ_TIMEOUT_SECONDS`         | Timeout of a model API call                           | `60`                  |
| `MAX_CONCURRENT_IMAGE_DECODES` | Images decoded at the same time per process           | `2`                   |
| `GLOBAL_DAILY_AI_LIMIT`        | Cap on model calls per UTC day across all users (`0` = off) | `0`             |
| `AUTH_RATE_LIMIT_PER_MINUTE`   | Per-IP limit for login/register/refresh/logout        | `10`                  |
| `TRUSTED_PROXY_HOPS`           | Trusted reverse proxies in front of the app (`0` = none, `1` on Render) | `0` |
| `CORS_ORIGINS`                 | Allowed frontend origin(s), comma-separated or JSON   | `http://localhost:3000` |

See `.env.example` for the full list, including Docker Compose Postgres
credentials.

## Running with Docker

```bash
docker compose up --build
```

This starts three services:

- `backend` - the FastAPI app on port `8000`
- `postgres` - PostgreSQL 16 on port `5432`
- `redis` - Redis 7 on port `6379`

## Deploying

The Render Blueprint lives at the repo root ([`../render.yaml`](../render.yaml))
and deploys this backend together with the frontend and Redis. On Render set
`TRUSTED_PROXY_HOPS=1` and `CORS_ORIGINS` to the exact frontend origin (no
trailing slash). Step-by-step instructions are in the
[root README](../README.md#deployment-render).

## Database Setup

No migration tool is included by design. On first boot, with
`AUTO_CREATE_TABLES=True`, the app creates the `users`, `daily_usages`, and
`translations` tables (and their indexes/constraints) automatically via
`Base.metadata.create_all`. From that point forward, any schema change is
the team's responsibility to apply manually (e.g. hand-written SQL).

Plan changes (`FREE` / `PLUS` / `DEVELOPER`) are applied directly in the
database - there is no payment system or self-service upgrade endpoint.

## Database Index Strategy

**users**
- Unique index on `email` - used for login lookups. Emails are stored
  lowercased and looked up with a plain equality comparison so this index is
  actually used.
- Unique index on `username` - used for registration uniqueness checks.
- Primary key index on `id` - automatic.

**daily_usages**
- Composite unique index on `(user_id, date)` - a user can only have one
  usage row per day, and the row is always looked up by exactly this pair:
  `WHERE user_id = ? AND date = CURRENT_DATE`.
- Index on `date` - used by the retention cleanup
  (`DELETE ... WHERE date < cutoff`). Databases created before this index
  existed need `migrations/2026_12_add_daily_usages_date_index.sql`.

**translations**
- Composite index on `(user_id, created_at)` - supports the history query
  `WHERE user_id = ? ORDER BY created_at DESC`. A standard ascending
  B-tree index is sufficient since PostgreSQL can scan it backwards just
  as efficiently as forwards.
- No indexes on `response_json`, `detected_languages`, or `target_language`
  since none of them are ever filtered or sorted on.

## Authentication Flow

1. `POST /auth/register` - creates a user with a bcrypt-hashed password.
2. `POST /auth/login` - verifies credentials, rejects blocked accounts,
   returns an access token (30 min) and a refresh token (30 days).
3. Every subsequent request sends `Authorization: Bearer <access_token>`.
4. `POST /auth/refresh` - exchanges a valid, non-revoked refresh token for
   a brand-new access/refresh pair. The old refresh token is consumed
   atomically (rotation), so it can never be redeemed twice: a second use
   of the same token is simply rejected.
5. `POST /auth/logout` - revokes the given refresh token server-side.

Refresh tokens are tracked in Redis by their unique `jti` claim, which is
what makes rotation/revocation possible without an extra database table.

**Blocked users:** `dependencies.auth.get_current_user` re-checks
`is_blocked` against the database on every request and caches a "blocked"
flag in Redis. `middlewares.blocked_user` uses that cached flag to reject
further requests from a blocked account before they even reach routing.

## Redis Caching

**Translation history** (`GET /translations/history`):

1. Check Redis for the requested page.
2. On a hit, return the cached page directly.
3. On a miss, query PostgreSQL, cache the result for 24 hours, then return it.
4. On new translation creation or history deletion, all cached pages for
   that user are invalidated immediately.

Invalidation is race-free: cached pages are keyed with a per-user
"generation" counter that is bumped on every write. A request that read the
database before a write stores its (now stale) page under the old
generation, so it is never served.

**Refresh tokens**, as described above, and **blocked-user flags** are also
stored in Redis.

## API Reference

All responses use a standard envelope:

```json
{ "success": true, "message": "Success", "data": {} }
```

```json
{ "success": false, "message": "Validation failed", "error": { "code": "VALIDATION_ERROR", "details": {} } }
```

| Method | Path                        | Auth required | Description                              |
|--------|-----------------------------|:--------------:|--------------------------------------------|
| POST   | `/auth/register`             | No             | Create a new account                        |
| POST   | `/auth/login`                 | No             | Log in, receive tokens                      |
| POST   | `/auth/refresh`               | No             | Exchange a refresh token for a new pair     |
| POST   | `/auth/logout`                | No             | Revoke a refresh token                      |
| GET    | `/users/me`                   | Yes            | Current user's profile + quota snapshot     |
| POST   | `/translate/image`            | Yes            | Translate text found in an uploaded image   |
| GET    | `/translations/history`       | Yes            | Paginated translation history               |
| DELETE | `/translations/history`       | Yes            | Delete all translation history              |
| GET    | `/health`                     | No             | Health check                                |

Full interactive documentation (request/response schemas, try-it-out) is
available at `/docs` once the app is running.

## Plans & Quotas

| Plan      | Daily image translations |
|-----------|---------------------------|
| FREE      | 5                          |
| PLUS      | 25                         |
| DEVELOPER | Unlimited                  |

Usage is tracked per calendar day in `daily_usages` (`usage_count` for
images; the legacy `video_usage_count` column is no longer used), created lazily on first use each day (no
reset job needed). The day boundary is 00:00 UTC. Usage rows older than 10
days are purged automatically whenever a new daily usage record is created -
there is no separate cleanup job.

### Database note

Video translation was removed. The `media_type` enum, the `video_usage_count`
column and `migrations/2026_07_add_video_translation_support.sql` are kept so
existing databases and old history rows keep working; no schema change is
needed.
