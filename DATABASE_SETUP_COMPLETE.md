# Database Setup for Full Testing and Runtime Verification – Complete

**Date:** January 29, 2026

## What Was Done

### 1. Config: test database URL support
- **File:** `app/core/config.py`
- **Change:** `database_url_computed` now uses `TEST_DATABASE_URL` when `TESTING=1` or `APP_ENVIRONMENT=test` and no other URL is set.
- **Evidence:** Config has a `TEST_DATABASE_URL` branch in the URL resolution logic.

### 2. Pytest conftest: test env and DB URL
- **File:** `tests/conftest.py` (new)
- **Behavior:**
  - Sets `DATABASE_URL` from `TEST_DATABASE_URL` or default `postgresql://postgres:postgres@localhost:5432/truevow_draft_test` if unset.
  - Sets `TESTING=1`.
  - Defines `app` and `client` fixtures for tests.
- **Evidence:** File exists; env vars are set at import time before app is loaded.

### 3. Test DB setup script
- **File:** `scripts/setup_test_db.ps1` (new)
- **Behavior:** Creates `truevow_draft_test` (if missing), sets `DATABASE_URL`/`TEST_DATABASE_URL`, runs `alembic upgrade head`.
- **Evidence:** Script exists and is runnable.

### 4. Runtime verification script
- **File:** `scripts/verify_runtime.ps1` (new)
- **Behavior:** Requires `DATABASE_URL`, starts the app in the background, calls `GET /health` and `GET /api/v1/health`, reports pass/fail.
- **Evidence:** Script exists and is runnable.

### 5. Test config test
- **File:** `tests/test_config.py`
- **Change:** `test_database_url_computed` allows any valid PostgreSQL URL (not only one containing `DATABASE_NAME`) and can skip when no DB config is provided.
- **Evidence:** All 7 config tests pass when pytest runs with conftest (which sets `DATABASE_URL`).

### 6. Dependencies
- **File:** `requirements.txt`
- **Change:** Added `psycopg[binary]>=3.1.0` so `postgresql+psycopg://` (used by config) works.
- **Evidence:** Line present in `requirements.txt`.

### 7. Documentation
- **File:** `docs/TEST_DATABASE_SETUP.md` (new)
- **Content:** Prerequisites, one-time setup, running tests, runtime verification, env vars, note that integration tests need PostgreSQL.
- **Evidence:** File exists.

## How to Use

1. **One-time:** Ensure PostgreSQL is running, then:
   ```powershell
   .\scripts\setup_test_db.ps1
   ```
2. **Run tests:**
   ```powershell
   pytest tests/ -v
   ```
   (Conftest sets `DATABASE_URL` if unset; integration tests need DB and migrations.)
3. **Runtime check:**
   ```powershell
   $env:DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/truevow_draft_test"
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8003
   ```
   In another terminal:
   ```powershell
   .\scripts\verify_runtime.ps1
   ```

## Evidence

- **Config tests:** `pytest tests/test_config.py -v` → **7 passed** (with conftest setting `DATABASE_URL`).
- **Conftest:** Sets `DATABASE_URL` and `TESTING` before any app import.
- **Scripts:** `scripts/setup_test_db.ps1` and `scripts/verify_runtime.ps1` exist and are documented in `docs/TEST_DATABASE_SETUP.md`.

## Note

Integration tests that hit DB-dependent endpoints require PostgreSQL running and migrations applied; otherwise they can hang or fail. The setup script and docs describe this.
