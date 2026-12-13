# changes.md

## 2026-12-09 — Autonomous code audit

### BUG-001 (MEDIUM) — CORS headers missing on 413/429/403 responses
- Files: backend/app/main.py, backend/tests/test_audit_round4.py
- Change: CORSMiddleware moved to be the outermost middleware.
- Tests: tests/test_audit_round4.py (2 tests, failed before fix) + full suite
- Result: PASSED (31 passed)

### BUG-002 (MEDIUM) — History cache invalidated before DB commit
- Files: backend/app/services/translation_service.py, backend/app/repositories/translation_repository.py, backend/tests/test_audit_round4.py
- Change: commit before invalidate_history in translate_image and delete_history.
- Tests: test_history_cache_invalidated_only_after_commit + full suite
- Result: PASSED (31 passed)

## 2026-12-09 — Autonomous code audit (round 5)

### BUG-003 (MEDIUM) — Custom validator failure returned HTTP 500; 422 body echoed raw input
- Files: backend/app/exceptions/handlers.py, backend/tests/test_audit_round5.py
- Change: RequestValidationError handler now returns only JSON-safe `type`/`loc`/`msg`. `exc.errors()` contained a `ValueError` instance (ctx.error) for `RegisterRequest.validate_username`, which JSON cannot serialize, so e.g. username "bad name!" produced a 500. `input` is no longer echoed back either.
- Tests: tests/test_audit_round5.py (2 tests, failed before fix) + full suite
- Result: PASSED (33 passed)

## 2026-12-09 — Autonomous code audit (round 6)

### SEC-001 (MEDIUM) — Frontend served without browser security headers
- Files: frontend/next.config.mjs
- Change: added X-Content-Type-Options, X-Frame-Options (clickjacking), Referrer-Policy, Permissions-Policy (camera allowed for CameraCapture only), HSTS; disabled X-Powered-By.
- Tests: config loaded with node and headers() output checked. `next build` NOT RUN (frontend dependencies not installed in this clone). Backend suite unaffected: 33 passed.
- Result: PASSED (config load) / NOT RUN (build)

## 2026-12-09 — Autonomous code audit (round 7)

### BUG-004 (MEDIUM) — EXIF orientation dropped, portrait phone photos sent to the model sideways
- Files: backend/app/services/translation_service.py, backend/tests/test_audit_round6.py
- Change: `ImageOps.exif_transpose` applied in `_prepare_for_model` before JPEG re-encoding (which strips EXIF). Reproduced: a 400x200 image with orientation=6 reached the model as 400x200 instead of 200x400.
- Tests: tests/test_audit_round6.py (failed before fix) + full suite
- Result: PASSED (34 passed)

### BUG-005 (LOW) — Camera capture at native resolution could exceed the 4000px API limit; preview object URLs leaked
- Files: frontend/src/components/CameraCapture.tsx, frontend/src/components/UploadCard.tsx
- Change: capture canvas scaled to max 4000px per side; object URL revoked on change/unmount.
- Tests: NOT RUN (frontend dependencies not installed; no frontend test suite exists)

## 2026-12-09 — Autonomous code audit (round 7)

### SEC-002 (HIGH) — next@14.2.35 had multiple published advisories
- Files: frontend/package.json, frontend/package-lock.json (new, ARCH-001), frontend/tsconfig.json, frontend/next-env.d.ts, .gitignore
- Change: next 14.2.35 -> 16.5.1 (React 18.3.1 kept; supported by next's peer range). tsconfig/next-env.d.ts were auto-updated by Next 16 (jsx: react-jsx). Lockfile committed so installs are reproducible. `.next/` ignored.
- Tests: `npm audit --omit=dev` -> 0 vulnerabilities; `next build` PASSED (all 6 routes prerendered). Backend suite unaffected: 34 passed. Browser runtime check of camera/upload flow NOT RUN.
- Result: PASSED (build/audit) / NOT RUN (manual UI)

## 2026-12-09 — Autonomous code audit (round 8)

### BUG-006 (MEDIUM) — Username that grows when lowercased overflowed String(50) -> HTTP 500 on register
- Files: backend/app/schemas/auth.py, backend/tests/test_audit_round7.py
- Change: `validate_username` now re-checks the length after `.lower()` (e.g. 50 x "İ" lowercases to 100 code points) and returns a 422 instead of hitting a DB DataError.
- Tests: tests/test_audit_round7.py (1 failed before fix) + full suite
- Result: PASSED (36 passed)

## 2026-12-09 — Autonomous code audit (round 8)

### SEC-003 (LOW) — No Content-Security-Policy while tokens live in localStorage
- Files: frontend/next.config.mjs
- Change: added a CSP header (self-only scripts/connect + the configured API origin, blob: for camera/preview, frame-ancestors none, object-src none).
- Tests: `tsc --noEmit` PASSED; `next build` PASSED. Browser runtime check of camera/upload flow NOT RUN.

### BUG-006 (LOW) — Concurrent 401s each redeemed the same single-use refresh token
- Files: frontend/src/lib/auth-context.tsx
- Change: withAuth now shares one in-flight refresh promise between concurrent callers.
- Tests: `tsc --noEmit` PASSED; `next build` PASSED. No frontend test suite exists; backend suite unaffected (36 passed).

## 2026-12-09 — Dead code and documentation cleanup

### DOC/CLEAN (LOW) — stale docs, missing example env files, unused code
- Files: README.md, backend/README.md, frontend/README.md, .gitignore, backend/.env.example (new), frontend/.env.local.example (new), backend/app/constants/errors.py, backend/app/exceptions/custom_exceptions.py, backend/app/schemas/common.py, backend/app/models/daily_usage.py, frontend/src/lib/friendly-error.ts
- Change: added the `.env.example` / `.env.local.example` files the READMEs referenced (and un-ignored the latter); fixed MAX_IMAGE_DIMENSION default (4000), Next.js version (16), CORS and target_language notes, test-suite statement; documented /auth/logout, request_size_limit middleware and the missing env vars; removed 10 never-emitted ErrorCodes, NotFoundException, RateLimitExceededException, ErrorDetail; removed frontend messages for codes the backend never sends (IMAGE_TOO_LARGE renamed to the real PAYLOAD_TOO_LARGE); updated stale video comments. `CacheService.get_refresh_token_owner` and `unmark_user_blocked` and the legacy video column/migration were kept on purpose (used by a test / documented for existing databases).
- Tests: backend pytest 36 passed; `tsc --noEmit` passed. `next build` NOT RUN.
- Result: PASSED

## 2026-12-09 — Audit follow-up: MEDIUM fixes, dead code and docs

### BUG-007 (MEDIUM) — Stale history page could be cached for 24h (read/write race)
- Files: backend/app/services/cache_service.py, backend/app/services/translation_service.py, backend/tests/test_medium_fixes.py
- Change: cached pages are keyed with a per-user generation counter that `invalidate_history` bumps. `get_history` captures the generation before reading the DB and stores under it, so a page read before a concurrent write can never be served afterwards. The per-user key index set was removed.
- Tests: tests/test_medium_fixes.py (3 cache tests, failed before the fix) + full suite
- Result: PASSED (42 passed)

### BUG-008 (MEDIUM) — Model-supplied target_language stored unvalidated (String(50) overflow -> HTTP 500 after a paid call, quota lost)
- Files: backend/app/services/translation_service.py, backend/tests/test_medium_fixes.py
- Change: the validated canonical language is stored and returned instead of the model's echoed value.
- Tests: test_model_supplied_target_language_is_not_stored (failed before the fix) + full suite
- Result: PASSED (42 passed)

### PERF-001 (MEDIUM) — Login lookup and usage retention cleanup could not use an index
- Files: backend/app/repositories/user_repository.py, backend/app/services/usage_service.py, backend/app/models/daily_usage.py, backend/migrations/2026_12_add_daily_usages_date_index.sql (new), backend/README.md, backend/tests/test_medium_fixes.py
- Change: email lookup uses a plain equality on the lowercased value (emails are stored lowercased) so the unique index is used; the retention DELETE now runs only when a user's daily row is created (not on every translation) and is backed by a new index on daily_usages.date. Existing databases need the new migration SQL run by hand.
- Tests: test_retention_cleanup_runs_only_when_daily_row_is_created (failed before the fix), test_daily_usage_date_index_is_declared + full suite. Index use against a real PostgreSQL was NOT RUN.
- Result: PASSED (42 passed)

### DOC/CLEAN (LOW) — second cleanup pass
- Files: README.md, backend/README.md, backend/app/main.py, backend/app/models/translation.py, backend/app/schemas/common.py, backend/app/exceptions/*.py, backend/docker-compose.yml, backend/tests/test_audit_fixes.py, frontend/src/lib/types.ts, frontend/package.json, frontend/next.config.mjs
- Change: corrected the target-language comment in types.ts (backend uses an allow-list), stale video docstring, middleware-order comment, README typos/refresh description/quota snapshot/UTC day/index strategy; documented the default-model caveat; removed unused imports, the broken `lint` script (no ESLint configured) and the obsolete compose `version` key; moved the NextConfig type annotation onto `nextConfig`; replaced the deprecated HTTP_422 constant.
- Tests: backend suite 42 passed.

## 2026-12-13 — Deployment docs and Render Blueprint

### DOC-001 — Setup and deploy instructions were incomplete or wrong
- Files: README.md, backend/README.md, frontend/README.md, render.yaml (moved from backend/render.yaml)
- Change: added a Render deployment guide (frontend must be a Node web service, not a static site; NEXT_PUBLIC_API_URL is baked in at build time; CORS_ORIGINS); listed every required `.env` value (POSTGRES_PASSWORD, 32+ char JWT_SECRET); localhost hosts for runs without Docker; Windows venv activation; requirements-dev.txt for pytest; Node 20.9+ requirement; fixed backend README's clone path.
- Blueprint: moved to the repo root, added `rootDir: backend` (Dockerfile was resolved against the repo root and not found) and a `transly-web` Node service for the frontend.
- Tests: render.yaml parsed with PyYAML; frontend `next build` passed with NEXT_PUBLIC_API_URL set. Blueprint not applied on Render.
