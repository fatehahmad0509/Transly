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

Requirements: Python 3.13 (or Docker) for the backend, Node.js 20.9+ for
the frontend.

```bash
git clone https://github.com/fatehahmad0509/Transly.git
cd Transly
```

### 1. Backend

```bash
cd backend
cp .env.example .env
```

Edit `.env` and replace every `CHANGE_ME`:

- `JWT_SECRET` — **at least 32 characters**, otherwise the app refuses to
  start. Generate one with
  `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- `GROQ_API_KEY` — your Groq API key.
- `POSTGRES_PASSWORD` **and** the password inside `DATABASE_URL` — they must
  be the same value. Docker Compose refuses to start without
  `POSTGRES_PASSWORD`.

Run with Docker (starts the API, PostgreSQL, and Redis together):

```bash
docker compose up --build
```

Or run locally without Docker. First change the hosts in `.env` from the
Compose service names to `localhost`:

```
DATABASE_URL=postgresql://transly:<password>@localhost:5432/transly
REDIS_URL=redis://localhost:6379/0
```

Then:

```bash
python3.13 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# make sure PostgreSQL and Redis are running, then:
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

### 3. Tests

```bash
cd backend
pip install -r requirements-dev.txt   # pytest is not in requirements.txt
pytest
```

## Deployment (Render)

The repo ships a [Render Blueprint](render.yaml) that creates the backend,
the frontend and a Redis (Key Value) instance in one go. PostgreSQL is not
part of it — use any Postgres (Neon, Render Postgres, …) and paste its URL
into `DATABASE_URL`; `postgres://` URLs with `sslmode` are normalized
automatically.

1. Render → **New → Blueprint** → select this repo.
2. Fill in the prompted values: `DATABASE_URL` and `GROQ_API_KEY` for the
   backend. The two cross-service URLs can only be known after the first
   deploy, so set them next.
3. Set the backend's `CORS_ORIGINS` to the frontend URL, e.g.
   `https://transly-web.onrender.com` — exact origin, no trailing slash,
   comma-separate several.
4. Set the frontend's `NEXT_PUBLIC_API_URL` to the backend URL, e.g.
   `https://transly-backend.onrender.com`, and **redeploy the frontend**.

Setting the services up by hand instead? The details that matter:

| | Backend | Frontend |
|---|---|---|
| Service type | Web Service, Docker | **Web Service, Node** — not a Static Site |
| Root directory | `backend` | `frontend` |
| Build / start | from the Dockerfile | `npm ci && npm run build` / `npm start` |
| Required env | `DATABASE_URL`, `REDIS_URL`, `JWT_SECRET`, `GROQ_API_KEY`, `CORS_ORIGINS`, `TRUSTED_PROXY_HOPS=1` (the `POSTGRES_*` values are only for Docker Compose) | `NEXT_PUBLIC_API_URL`, `NODE_VERSION=22` |

Why the frontend can't be a Static Site: it is not a static export, and its
security headers (CSP, HSTS, frame protection) are set in
`next.config.mjs`, which only a running Next.js server applies.
`NEXT_PUBLIC_API_URL` is baked into the bundle **and** into the CSP's
`connect-src` at build time — if it is missing or changed without a
redeploy, the browser blocks every API call.

On the free plan both services sleep when idle; the first request after a
pause can take 30–60 seconds.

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
- **No CI pipeline** — the backend has a pytest suite (see
  [Tests](#3-tests)), but it is not run automatically yet. The frontend has no automated tests.
- **No Alembic / migration tool** — schema changes are applied by hand
  (see `backend/migrations/`) rather than through a migration framework.

## License

Licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE). You may read, learn from and use this code for noncommercial purposes; commercial use is not permitted.
