"""Seed validation rules into the new LEVERAGE database via Supabase transaction pooler."""
import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv

# Load .env.local
project_root = Path(__file__).resolve().parent
env_file = project_root / ".env.local"
if env_file.exists():
    load_dotenv(env_file)

# Resolve database URL - prioritize transaction pooler (port 6543, psycopg3 compatible)
db_url = None
for key in [
    "TENANT_LEVERAGE_APP_DATABASE_TRANSACTION_POOLER_URL",
    "TENANT_LEVERAGE_APP_DATABASE_SESSION_POOLER_URL",
    "TENANT_LEVERAGE_APP_DATABASE_DIRECT_CONNECTION_URL",
    "LEVERAGE_DATABASE_TRANSACTION_POOLER_URL",
    "LEVERAGE_DATABASE_SESSION_POOLER_URL",
    "LEVERAGE_DATABASE_DIRECT_CONNECTION_URL",
]:
    val = os.getenv(key)
    if val and (val.startswith("postgresql") or val.startswith("postgres")):
        db_url = val
        break

if not db_url:
    print("ERROR: No database URL found in environment")
    sys.exit(1)

# Normalize URL for psycopg
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
# Keep plain postgresql:// for direct psycopg (no +psycopg driver suffix needed)
print(f"Using URL: {db_url[:60]}...")

# Add Supabase pooler compatibility parameters
if "pooler.supabase.com" in db_url:
    separator = "&" if "?" in db_url else "?"
    db_url += separator + "channel_binding=disable"

import psycopg

print("Connecting to database...")
conn = psycopg.connect(
    db_url,
    autocommit=True,
    prepare_threshold=None,
    sslmode="require",
    options="-c search_path=leverage,public",
)
cursor = conn.cursor()

# Verify connection and schema
cursor.execute("SELECT current_database(), current_user")
result = cursor.fetchone()
print(f"Connected: database={result[0]}, user={result[1]}")

# Check existing row count
cursor.execute("SELECT COUNT(*) FROM leverage.validation_rules")
existing = cursor.fetchone()[0]
print(f"Existing validation_rules rows: {existing}")

if existing > 0:
    print(f"WARNING: {existing} validation rules already exist. Seeds use ON CONFLICT DO UPDATE, so this is safe.")

# Get seed files
seeds_dir = project_root / "database" / "seeds"
all_sql_files = sorted(seeds_dir.glob("*.sql"))

# Filter out non-seed files (fixes, updates, verification scripts)
seed_files = [
    f for f in all_sql_files
    if not f.name.startswith(("fix_", "update_", "verify_", "remediate_"))
]

print(f"\nFound {len(seed_files)} seed files to execute")
print(f"Starting seeding...\n")

success_count = 0
error_count = 0
error_log_path = project_root / "logs" / "seed_errors.log"
error_log_path.parent.mkdir(exist_ok=True)

# Clear previous error log
with open(error_log_path, "w", encoding="utf-8") as lf:
    lf.write(f"LEVERAGE Database Seed Error Log\nStarted: {time.strftime('%Y-%m-%d %H:%M:%S')}\n{'='*60}\n\n")

start_time = time.time()

for i, seed_file in enumerate(seed_files, 1):
    try:
        sql = seed_file.read_text(encoding="utf-8")
        if not sql.strip():
            success_count += 1
            continue
        cursor.execute(sql)
        success_count += 1
        if i % 100 == 0:
            elapsed = time.time() - start_time
            print(f"  Progress: {i}/{len(seed_files)} ({i/len(seed_files)*100:.1f}%) - {success_count} success, {error_count} errors - {elapsed:.1f}s")
    except Exception as e:
        error_count += 1
        error_msg = str(e)[:200]
        with open(error_log_path, "a", encoding="utf-8") as lf:
            lf.write(f"\nFILE: {seed_file.name}\nERROR: {error_msg}\nTIME: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        if error_count <= 10:
            print(f"  ERROR [{i}]: {seed_file.name}: {error_msg[:100]}")
        # Rollback to clear failed transaction state (psycopg3 InFailedSqlTransaction)
        try:
            conn.rollback()
        except Exception:
            pass  # rollback itself may fail if not in a transaction

elapsed = time.time() - start_time

# Final row count (with rollback protection)
try:
    cursor.execute("SELECT COUNT(*) FROM leverage.validation_rules")
    final_count = cursor.fetchone()[0]
except Exception:
    conn.rollback()
    cursor.execute("SELECT COUNT(*) FROM leverage.validation_rules")
    final_count = cursor.fetchone()[0]

print(f"\n{'='*60}")
print(f"SEED COMPLETE")
print(f"  Files executed: {len(seed_files)}")
print(f"  Success: {success_count}")
print(f"  Errors: {error_count}")
print(f"  Time: {elapsed:.1f}s")
print(f"  validation_rules rows: {existing} -> {final_count} (+{final_count - existing})")
print(f"  Error log: {error_log_path}")
print(f"{'='*60}")

# Count rows in all leverage tables (with rollback protection)
try:
    cursor.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = 'leverage' AND table_type = 'BASE TABLE' "
        "ORDER BY table_name"
    )
    tables = [row[0] for row in cursor.fetchall()]
except Exception:
    conn.rollback()
    cursor.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = 'leverage' AND table_type = 'BASE TABLE' "
        "ORDER BY table_name"
    )
    tables = [row[0] for row in cursor.fetchall()]
print("\nTable row counts:")
for table in tables:
    try:
        cursor.execute(f'SELECT COUNT(*) FROM leverage."{table}"')
        count = cursor.fetchone()[0]
        print(f"  leverage.{table}: {count}")
    except Exception as e:
        try:
            conn.rollback()
        except Exception:
            pass
        try:
            cursor.execute(f'SELECT COUNT(*) FROM leverage."{table}"')
            count = cursor.fetchone()[0]
            print(f"  leverage.{table}: {count}")
        except Exception as e2:
            print(f"  leverage.{table}: ERROR - {str(e2)[:80]}")

conn.close()