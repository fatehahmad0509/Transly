# Changes

## 2026-12-09 — autonomus-code-auditor, round 1

| ID | Files | Change | Tests |
|----|-------|--------|-------|
| SEC-001 | backend/requirements.txt, requirements-dev.txt | Upgraded pinned deps (Pillow 11.0.0→13.0.0, starlette via fastapi 0.115.6→0.166.0, python-multipart 0.0.20→0.0.34, etc.); added dev requirements | pip-audit: no known vulnerabilities; 26 pytest PASSED |
| BUG-001 | backend/app/core/security.py | bcrypt>=5 raises on >72-byte passwords (500 on register); truncate explicitly, same as bcrypt 4 | test_long_password_hashes_and_verifies PASSED |
| SEC-002 | backend/app/services/auth_service.py, cache_service.py | Refresh-token rotation made atomic (GETDEL) — token could be redeemed twice concurrently | concurrency test PASSED |
| BUG-002 | backend/app/services/auth_service.py | Concurrent registration hit unique index → 500; now 409 | PASSED |
| SEC-003 | backend/app/utils/jwt.py | decode requires exp/iat/sub/type claims | PASSED |
| SEC-004 | backend/app/core/config.py | JWT_SECRET must be >=32 chars | suite PASSED |
