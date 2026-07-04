"""
TrueVow LEVERAGE Service - Database Rebuild Script v4.0

Rebuilds the LEVERAGE database from scratch using the v4.0 schema.
Steps:
  1. Drop existing draft and leverage schemas (if they exist)
  2. Create schemas and all 17 tables from leverage_full_schema_v4.sql
  3. Execute all seed files from database/seeds/
  4. Report table row counts

Usage:
  python scripts/rebuild_leverage_database_v4.py
  python scripts/rebuild_leverage_database_v4.py --skip-seed   # Skip seed execution
  python scripts/rebuild_leverage_database_v4.py --dry-run     # Show what would be done
"""

import os
import sys
import glob
import time
import argparse
from pathlib import Path
from urllib.parse import urlparse

# ---------------------------------------------------------------------------
# Resolve project root (3 levels up from this script)
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent

# ---------------------------------------------------------------------------
# Load .env.local manually (no dotenv dependency)
# ---------------------------------------------------------------------------
def load_env_local(env_path: Path) -> dict:
    """Load .env.local into a dict, returning key-value pairs."""
    env = {}
    if not env_path.exists():
        print(f"WARNING: {env_path} not found")
        return env
    with open(env_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and value:
                env[key] = value
    return env


def get_database_url(env: dict) -> str:
    """Resolve database URL from env dict.
    
    For DDL/seed operations, prefer the DIRECT connection URL
    (not pooler) since we need DDL privileges and long-lived connections.
    """
    # For rebuild scripts, try session pooler first (works from local machines)
    # Direct connection often fails due to DNS/firewall issues
    # NOTE: Supabase session pooler on port 5432 often fails with psycopg3.
    #       Transaction pooler on port 6543 works better but may not support DDL.
    #       We try both.
    for key in [
        "TENANT_LEVERAGE_APP_DATABASE_SESSION_POOLER_URL",
        "TENANT_LEVERAGE_APP_DATABASE_TRANSACTION_POOLER_URL",
        "TENANT_LEVERAGE_APP_DATABASE_DIRECT_CONNECTION_URL",
        "LEVERAGE_DATABASE_SESSION_POOLER_URL",
        "LEVERAGE_DATABASE_TRANSACTION_POOLER_URL",
        "LEVERAGE_DATABASE_DIRECT_CONNECTION_URL",
        "TENANT_APPLICATION_DATABASE_SESSION_POOLER_URL",
        "TENANT_DRAFT_APP_DATABASE_SESSION_POOLER_URL",
        "DATABASE_URL",
        "TENANT_APPLICATION_DATABASE_URL",
    ]:
        url = env.get(key)
        if url and (url.startswith("postgresql") or url.startswith("postgres")):
            return url
    # Fallback: build from parts
    pw = env.get("DATABASE_PASSWORD")
    if pw:
        return (
            f"postgresql://{env.get('DATABASE_USER', 'postgres')}:{pw}"
            f"@{env.get('DATABASE_HOST', 'localhost')}:{env.get('DATABASE_PORT', '5432')}"
            f"/{env.get('DATABASE_NAME', 'postgres')}"
        )
    raise ValueError(
        "No database URL found in .env.local. Set TENANT_LEVERAGE_APP_DATABASE_SESSION_POOLER_URL, "
        "LEVERAGE_DATABASE_SESSION_POOLER_URL, or LEVERAGE_DATABASE_DIRECT_CONNECTION_URL."
    )


def normalize_url(url: str) -> str:
    """Normalize database URL.
    
    For psycopg3, keep the postgresql:// prefix.
    The psycopg driver can be specified via the connection string parameter.
    For DDL scripts using psycopg directly, we use plain postgresql://
    """
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    # Do NOT convert to postgresql+psycopg:// for direct psycopg usage
    # The import `import psycopg` handles the driver selection
    return url


# ---------------------------------------------------------------------------
# SQL execution helpers
# ---------------------------------------------------------------------------

def execute_sql_file(cursor, filepath: Path, label: str = "") -> bool:
    """Execute a SQL file. Returns True on success, False on failure."""
    try:
        sql = filepath.read_text(encoding="utf-8")
        if not sql.strip():
            return True  # Empty file, skip
        cursor.execute(sql)
        return True
    except Exception as e:
        print(f"  ERROR in {label or filepath.name}: {e}")
        # Log to file for later review
        log_path = PROJECT_ROOT / "logs" / "seed_errors.log"
        log_path.parent.mkdir(exist_ok=True)
        with open(log_path, "a", encoding="utf-8") as lf:
            lf.write(f"\n{'='*60}\n")
            lf.write(f"FILE: {filepath.name}\n")
            lf.write(f"ERROR: {e}\n")
            lf.write(f"TIME: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        return False


def get_seed_files(seeds_dir: Path) -> list:
    """Get all seed SQL files in a deterministic order."""
    patterns = [
        "seed_primary_sol_authority_states_01_26.sql",
        "seed_primary_sol_authority_states_27_50.sql",
        "seed_*_car_accident_rules.sql",
        "seed_*_rules.sql",
        "seed_*.sql",          # All other seed files
        "*_ak_*.sql",          # State-specific (bankruptcy, employment, etc.)
        "*_al_*.sql",
        "*_az_*.sql",
    ]
    # Just collect all .sql files and sort them
    all_files = sorted(seeds_dir.glob("*.sql"))
    # Filter out fix_ and update_ and verify_ files (those are one-time migration scripts)
    seed_files = [
        f for f in all_files
        if not f.name.startswith(("fix_", "update_", "verify_", "remediate_"))
    ]
    return seed_files


def count_rows(cursor, schema: str) -> dict:
    """Count rows in all tables in a schema."""
    cursor.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = %s AND table_type = 'BASE TABLE' ORDER BY table_name",
        (schema,),
    )
    tables = [row[0] for row in cursor.fetchall()]
    counts = {}
    for table in tables:
        try:
            cursor.execute(f'SELECT COUNT(*) FROM {schema}."{table}"')
            count = cursor.fetchone()[0]
            counts[table] = count
        except Exception:
            counts[table] = -1
    return counts


# ---------------------------------------------------------------------------
# Main rebuild
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Rebuild LEVERAGE database v4.0")
    parser.add_argument("--skip-seed", action="store_true", help="Skip seed file execution")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done without executing")
    parser.add_argument("--schema-only", action="store_true", help="Only create schemas and tables, no seeds")
    args = parser.parse_args()

    # Load environment
    env_path = PROJECT_ROOT / ".env.local"
    env = load_env_local(env_path)

    db_url = get_database_url(env)
    db_url = normalize_url(db_url)

    # Parse for display
    parsed = urlparse(db_url.replace("postgresql+psycopg://", "postgresql://"))
    print(f"Database host: {parsed.hostname}")
    print(f"Database name: {parsed.path.lstrip('/')}")

    if args.dry_run:
        print("\nDRY RUN - would execute the following:")
        print(f"  1. Drop schemas: draft, leverage (CASCADE)")
        print(f"  2. Create schemas from: database/schemas/leverage_full_schema_v4.sql")
        if not args.skip_seed and not args.schema_only:
            seeds_dir = PROJECT_ROOT / "database" / "seeds"
            seed_files = get_seed_files(seeds_dir)
            print(f"  3. Execute {len(seed_files)} seed files from database/seeds/")
        return

    # Import psycopg
    try:
        import psycopg
    except ImportError:
        print("ERROR: psycopg module not found. Install with: pip install psycopg[binary]")
        sys.exit(1)

    # Connect
    print(f"\nConnecting to database...")
    try:
        # For Supabase pooler URLs, we need to set the search_path and prepare statement settings
        # channel_binding=disable is needed for Supabase pooler compatibility
        conn_params = {
            'autocommit': True,
            'prepare_threshold': None,  # Required for Supabase pooler
            'sslmode': 'require',  # Required for Supabase connections
            'options': '-c search_path=leverage,public'
        }
        # Add channel_binding=disable for Supabase pooler compatibility
        if 'pooler.supabase.com' in db_url:
            db_url = db_url + ('&' if '?' in db_url else '?') + 'channel_binding=disable'
        conn = psycopg.connect(db_url, **conn_params)
    except Exception as e:
        print(f"ERROR: Could not connect to database: {e}")
        # Try alternative URLs
        alt_urls = []
        for key in ["TENANT_LEVERAGE_APP_DATABASE_TRANSACTION_POOLER_URL",
                     "TENANT_DRAFT_APP_DATABASE_SESSION_POOLER_URL",
                     "TENANT_APPLICATION_DATABASE_SESSION_POOLER_URL"]:
            alt = env.get(key)
            if alt and alt != db_url:
                alt_urls.append((key, normalize_url(alt)))
        
        for key, alt_url in alt_urls:
            print(f"Trying alternative: {key}...")
            try:
                alt_params = {
                    'autocommit': True,
                    'prepare_threshold': None,
                    'sslmode': 'require',
                    'options': '-c search_path=leverage,public'
                }
                if 'pooler.supabase.com' in alt_url:
                    alt_url = alt_url + ('&' if '?' in alt_url else '?') + 'channel_binding=disable'
                conn = psycopg.connect(alt_url, **alt_params)
                db_url = alt_url  # Update for display
                print(f"Connected using {key}")
                break
            except Exception as e2:
                print(f"  Also failed: {e2}")
        else:
            print("All connection attempts failed.")
            sys.exit(1)

    cursor = conn.cursor()
    print("Connected successfully.")

    # -------------------------------------------------------------------------
    # Step 1: Drop existing schemas
    # -------------------------------------------------------------------------
    print("\n" + "="*60)
    print("STEP 1: Dropping existing schemas (if they exist)...")
    print("="*60)

    try:
        cursor.execute("DROP SCHEMA IF EXISTS leverage CASCADE")
        print("  Dropped schema: leverage")
    except Exception as e:
        print(f"  Warning dropping leverage schema: {e}")

    try:
        cursor.execute("DROP SCHEMA IF EXISTS draft CASCADE")
        print("  Dropped schema: draft")
    except Exception as e:
        print(f"  Warning dropping draft schema: {e}")

    # -------------------------------------------------------------------------
    # Step 2: Create schemas and tables from v4.0 DDL
    # -------------------------------------------------------------------------
    print("\n" + "="*60)
    print("STEP 2: Creating schemas and tables from v4.0 DDL...")
    print("="*60)

    schema_file = PROJECT_ROOT / "database" / "schemas" / "leverage_full_schema_v4.sql"
    if not schema_file.exists():
        print(f"ERROR: Schema file not found: {schema_file}")
        sys.exit(1)

    start = time.time()
    success = execute_sql_file(cursor, schema_file, "leverage_full_schema_v4.sql")
    elapsed = time.time() - start

    if success:
        print(f"  Schema DDL executed successfully ({elapsed:.1f}s)")
    else:
        print(f"  Schema DDL had errors ({elapsed:.1f}s)")
        sys.exit(1)

    # Verify tables were created
    for schema_name in ["draft", "leverage"]:
        cursor.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = %s AND table_type = 'BASE TABLE' ORDER BY table_name",
            (schema_name,),
        )
        tables = [row[0] for row in cursor.fetchall()]
        print(f"\n  {schema_name} schema: {len(tables)} tables created")
        for t in tables:
            print(f"    - {schema_name}.{t}")

    # -------------------------------------------------------------------------
    # Step 3: Execute seed files
    # -------------------------------------------------------------------------
    if not args.skip_seed and not args.schema_only:
        print("\n" + "="*60)
        print("STEP 3: Executing seed files...")
        print("="*60)

        seeds_dir = PROJECT_ROOT / "database" / "seeds"
        seed_files = get_seed_files(seeds_dir)
        print(f"  Found {len(seed_files)} seed files")

        success_count = 0
        error_count = 0
        skip_count = 0
        start = time.time()

        for i, seed_file in enumerate(seed_files, 1):
            # Skip empty files
            try:
                size = seed_file.stat().st_size
                if size == 0:
                    skip_count += 1
                    continue
            except OSError:
                skip_count += 1
                continue

            if i % 100 == 0 or i == len(seed_files):
                print(f"  Progress: {i}/{len(seed_files)} files ({success_count} ok, {error_count} errors)")

            ok = execute_sql_file(cursor, seed_file, seed_file.name)
            if ok:
                success_count += 1
            else:
                error_count += 1

        elapsed = time.time() - start
        print(f"\n  Seed execution complete ({elapsed:.1f}s)")
        print(f"    Success: {success_count}")
        print(f"    Errors:  {error_count}")
        print(f"    Skipped: {skip_count} (empty files)")

        if error_count > 0:
            print(f"    See logs/seed_errors.log for details")

    # -------------------------------------------------------------------------
    # Step 4: Verify row counts
    # -------------------------------------------------------------------------
    print("\n" + "="*60)
    print("STEP 4: Verifying row counts...")
    print("="*60)

    for schema_name in ["draft", "leverage"]:
        counts = count_rows(cursor, schema_name)
        total = sum(v for v in counts.values() if v >= 0)
        print(f"\n  {schema_name} schema ({total} total rows):")
        for table, count in counts.items():
            marker = "" if count >= 0 else " (ERROR)"
            print(f"    {table}: {count:,}{marker}")

    # -------------------------------------------------------------------------
    # Done
    # -------------------------------------------------------------------------
    cursor.close()
    conn.close()
    print("\n" + "="*60)
    print("REBUILD COMPLETE")
    print("="*60)


if __name__ == "__main__":
    main()
