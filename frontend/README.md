# Transly — Web

Next.js (App Router + TypeScript + Tailwind) frontend for the Transly backend.
Covers register/login, photo upload + translation, translation history, and
the daily quota badge.

## Setup

Requires Node.js 20.9+ (Next.js 16). From the repo root:

```bash
cd frontend
npm install
cp .env.local.example .env.local
```

Edit `.env.local` and point it at your deployed (or local) backend:

```
NEXT_PUBLIC_API_URL=https://your-transly-backend.onrender.com
```

Then:

```bash
npm run dev
```

Open http://localhost:3000.

## How it's wired to the backend

- `src/lib/types.ts` — TypeScript types mirroring the backend's Pydantic
  schemas exactly (`StandardResponse`, `UserProfile`, `TranslationResult`,
  etc.). Keep these in sync if you change the backend's `app/schemas/*`.
- `src/lib/api.ts` — one function per endpoint (`register`, `login`,
  `refreshTokens`, `getMe`, `translateImage`, `getHistory`,
  `deleteHistory`). Every function throws `ApiError` (with the backend's
  error `code`) on failure.
- `src/lib/auth-context.tsx` — stores the access/refresh token pair in
  `localStorage`, rehydrates the session on load, and exposes `withAuth()`,
  which transparently refreshes an expired access token and retries the
  request once — pages never have to think about token expiry.
- `src/lib/friendly-error.ts` — maps backend error codes (e.g.
  `DAILY_LIMIT_EXCEEDED`) to plain-language messages shown in the UI.

## Pages

| Route              | Purpose                                              |
| ------------------- | ----------------------------------------------------- |
| `/login`            | Sign in                                                |
| `/register`         | Create an account (auto logs in after, since `/auth/register` doesn't return tokens) |
| `/translate`        | Upload a photo, pick a target language, see results   |
| `/history`          | Paginated translation history, expandable, clear-all  |

`/` just redirects to `/translate` or `/login` depending on session state.

## Target language list

The backend only accepts `target_language` values from a fixed allow-list
(`backend/app/constants/languages.py`), because the value ends up in the model
prompt. This UI uses a dropdown (`TARGET_LANGUAGES` in `src/lib/types.ts`) so
every request sends one exact, known-good string. When you add a language, add
it to **both** `TARGET_LANGUAGES` and the backend list.

## Deploying

Deploy this as a **Node web service** (`next start`), not as a static site.
The app is not a static export, and its security headers (CSP, HSTS, frame
protection) are set in `next.config.mjs`, which only a running Next.js
server applies. On a static host the pages 404 or the headers are silently
dropped.

On Render (the root [`render.yaml`](../render.yaml) Blueprint sets this up):

| Setting        | Value                                    |
| -------------- | ---------------------------------------- |
| Service type   | Web Service, runtime Node                |
| Root directory | `frontend`                               |
| Build command  | `npm ci && npm run build`                |
| Start command  | `npm start`                              |
| Env vars       | `NEXT_PUBLIC_API_URL`, `NODE_VERSION=22` |

Vercel also works out of the box: set the project's root directory to
`frontend` and add `NEXT_PUBLIC_API_URL`.

## Notes for production

- `NEXT_PUBLIC_API_URL` is inlined at **build** time, into the JS bundle and
  into the CSP's `connect-src`. Set it before the first build, and redeploy
  after changing it. A missing value makes the browser block every API call.
- Set the backend's `CORS_ORIGINS` env var to your deployed frontend origin
  (exact origin, no trailing slash). The default only allows
  `http://localhost:3000`, and wildcards are not used. Preview deployments
  with their own URLs need to be added as well.
- Access tokens live 30 minutes; the app refreshes them automatically, but a
  fully expired refresh token logs the user out and redirects to `/login`.
