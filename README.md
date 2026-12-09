# Transly

Transly lets you snap a photo and instantly get every piece of text in it
detected and translated, powered by a vision model on Groq. Point it at a
menu, a street sign or a screenshot and get a clean, translated breakdown
back.

This repository is a monorepo containing both halves of the app:

```
transly/
├── backend/    FastAPI + PostgreSQL + Redis API (Python)
└── frontend/   Next.js web client (TypeScript)
```

## Features

- **Photo translation** — upload or snap a photo; every piece of readable
  text in it is detected, its source language identified, and translated
  into your chosen target language.
- **Accounts & quotas** — email/password auth with JWT access + refresh
  tokens, and per-plan daily translation limits (FREE / PLUS / DEVELOPER).
- **Translation history** — paginated, cached, with a one-click "delete
  all" option.
- **Production-minded backend** — layered architecture (router → service →
  repository → database), Redis-backed caching and rate limiting, blocked-
  user enforcement, and a Dockerized deployment.

## Tech Stack

**Backend:** Python 3.13 · FastAPI · Uvicorn · SQLAlchemy (async) ·
PostgreSQL (asyncpg) · Redis · PyJWT · Pydantic v2 · Pillow · Groq API ·
Docker

**Frontend:** Next.js 16 (App Router) · TypeScript · Tailwind CSS

## Getting Started

### 1. Backend

```bash
cd backend
cp .env.example .env
# edit .env: at minimum set JWT_SECRET and GROQ_API_KEY
```

Run with Docker (starts the API, PostgreSQL, and Redis together):

```bash
docker compose up --build
```

Or run locally without Docker:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# make sure PostgreSQL and Redis are running and DATABASE_URL / REDIS_URL
# in .env point to them, then:
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`, with interactive docs at
`http://localhost:8000/docs`.

See [`backend/README.md`](backend/README.md) for the full environment
variable reference, database index strategy, auth flow, and caching
details.

### 2. Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
```

Point `.env.local` at your backend:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Then:

```bash
npm run dev
```

Open `http://localhost:3000`.

See [`frontend/README.md`](frontend/README.md) for how the frontend is
wired to the backend and a page-by-page breakdown.

## API Reference

All responses use a standard envelope:

```json
{ "success": true, "message": "Success", "data": {} }
```

```json
{ "success": false, "message": "Validation failed", "error": { "code": "VALIDATION_ERROR", "details": {} } }
```

| Method | Path                     | Auth required | Description                                                            |
|--------|--------------------------|:--------------:|--------------------------------------------------------------------------|
| POST   | `/auth/register`         | No             | Create a new account                                                    |
| POST   | `/auth/login`            | No             | Log in, receive tokens                                                  |
| POST   | `/auth/refresh`          | No             | Exchange a refresh token for a new access/refresh pair (rotation)       |
| POST   | `/auth/logout`           | No             | Revoke a refresh token                                                  |
| GET    | `/users/me`              | Yes            | Current user's profile + quota snapshot                                 |
| POST   | `/translate/image`       | Yes            | Translate text found in an uploaded image                               |
| GET    | `/translations/history`  | Yes            | Paginated translation history                                           |
| DELETE | `/translations/history`  | Yes            | Delete all translation history                                          |
| GET    | `/health`                | No             | Health check                                                            |

Full interactive documentation (request/response schemas, try-it-out) is
available at `/docs` once the backend is running.

## Plans & Quotas

| Plan      | Daily photo translations |
|-----------|--------------------------|
| FREE      | 5                        |
| PLUS      | 25                       |
| DEVELOPER | Unlimited                |

Usage resets daily at 00:00 UTC.
Plan changes are applied directly in the database — there's no payment
system or self-service upgrade flow.

## Known Limitations

- **Default model is unverified.** `GROQ_MODEL` defaults to `qwen/qwen3.6-27b`; check it is currently available as a vision-capable model on your Groq account.
- **Free-tier model limits.** The default Groq model (`GROQ_MODEL`) runs under Groq's rate limits; set `GROQ_MODEL` to any other vision-capable Groq model if it is retired or throttled.
- **No CI pipeline** — the backend has a pytest suite (`cd backend && pytest`),
  but it is not run automatically yet. The frontend has no automated tests.
- **No Alembic / migration tool** — schema changes are applied by hand
  (see `backend/migrations/`) rather than through a migration framework.

## License

Licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE). You may read, learn from and use this code for noncommercial purposes; commercial use is not permitted.
