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
