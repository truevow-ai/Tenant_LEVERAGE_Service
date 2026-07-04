# Test Database Setup

Full testing and runtime verification require a PostgreSQL test database.

## 1. Prerequisites

- **Python venv activated** and **dependencies installed:**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  pip install -r requirements.txt
  ```
  (Fixes “No module named pytest” if you see it.)  
  On Python 3.13, if `pydantic-core` fails with “Rust not found”, requirements use `pydantic>=2.6` so pip can pick a version with pre-built wheels.
- PostgreSQL (or use existing `DATABASE_URL` / `TENANT_APP_DATABASE_URL` in `.env.local`).
- Default test URL: `postgresql://postgres:postgres@localhost:5432/truevow_draft_test`

## 2. One-time setup (PowerShell)

From the project root:

```powershell
.\scripts\setup_test_db.ps1
```

**If you use .env.local** (e.g. with `DATABASE_URL` or `TENANT_APP_DATABASE_URL`): the script loads it and runs migrations only (no local DB creation).

**If you use local PostgreSQL:** set your password first, then run the script:

```powershell
$env:PGPASSWORD = "your_postgres_password"
.\scripts\setup_test_db.ps1
```

The script will:

- Create database `truevow_draft_test` if it does not exist (when not using existing DATABASE_URL).
- Set `DATABASE_URL` and `TEST_DATABASE_URL` for the session.
- Run `alembic upgrade head` to apply migrations.

If `psql` is not on PATH, create the database manually:

```sql
CREATE DATABASE truevow_draft_test;
```

Then set env and run migrations:

```powershell
$env:DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/truevow_draft_test"
python -m alembic upgrade head
```

## 3. Running tests

With the test DB created and migrations applied:

```powershell
# Run tests (use python -m pytest so venv is used)
python -m pytest tests/ -v

# Or set URL explicitly first
$env:DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/truevow_draft_test"
python -m pytest tests/ -v
```

**Note:** Use `python -m pytest` so the virtualenv’s pytest is used.

## 4. Runtime verification

Start the app using the test database:

```powershell
$env:DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/truevow_draft_test"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8003
```

Then in another terminal:

```powershell
# Full script name (not .\scripts\ver)
.\scripts\verify_runtime.ps1
```

Or call the endpoints directly:

```powershell
Invoke-RestMethod -Uri http://localhost:8003/health
Invoke-RestMethod -Uri http://localhost:8003/api/v1/health
```

## 5. Runtime verification script

After starting the app (see §4), run (full script name):

```powershell
.\scripts\verify_runtime.ps1
```

This hits `GET /health` and `GET /api/v1/health` and reports success or failure.

## 6. Environment variables

| Variable            | Purpose                          |
|--------------------|----------------------------------|
| `DATABASE_URL`     | Main DB URL (used by app/tests)  |
| `TEST_DATABASE_URL`| Test DB URL (fallback in tests)  |
| `TESTING`          | Set to `1` by pytest conftest    |

If `DATABASE_URL` is not set when pytest runs, `tests/conftest.py` sets it to the default test URL. **Integration tests that call DB-dependent endpoints require PostgreSQL running and migrations applied**; otherwise they may hang or fail.
