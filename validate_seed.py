"""Comprehensive validation of seeding screwups and data quality issues.
Checks: dropped constraints, schema drift, data quality, missing data, type mismatches."""
import os, psycopg
from pathlib import Path
from dotenv import load_dotenv
import json

load_dotenv(Path(".env.local"))
db_url = os.getenv("TENANT_LEVERAGE_APP_DATABASE_TRANSACTION_POOLER_URL")
if db_url and db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
if "pooler.supabase.com" in db_url:
    sep = "&" if "?" in db_url else "?"
    db_url += sep + "channel_binding=disable"

conn = psycopg.connect(db_url, autocommit=True, prepare_threshold=None, sslmode="require")
cur = conn.cursor()

issues = []

def add_issue(category, severity, description):
    issues.append({"category": category, "severity": severity, "description": description})
    icon = "CRITICAL" if severity == "critical" else "WARNING" if severity == "warning" else "INFO"
    print(f"  [{icon}] {category}: {description}")

print("=" * 70)
print("COMPREHENSIVE SEED VALIDATION AUDIT")
print("=" * 70)

# ============================================================================
# 1. DROPPED CONSTRAINTS CHECK
# ============================================================================
print("\n--- 1. DROPPED CONSTRAINTS ---")
cur.execute("""
    SELECT constraint_name, constraint_type 
    FROM information_schema.table_constraints 
    WHERE table_schema = 'leverage' AND table_name = 'validation_rules'
    ORDER BY constraint_name
""")
constraints = [(r[0], r[1]) for r in cur.fetchall()]
print(f"  Current constraints on validation_rules: {len(constraints)}")

expected_constraints = [
    "check_template_has_template_name",
    "check_validator_level",
    "check_template_has_no_tenant",
    "check_tenant_rule_has_tenant",
]
for ec in expected_constraints:
    found = any(c[0] == ec for c in constraints)
    if not found:
        add_issue("DROPPED_CONSTRAINT", "critical", f"Constraint '{ec}' was dropped during seeding and never restored")

# ============================================================================
# 2. SCHEMA DRIFT vs ALEMBIC MIGRATIONS
# ============================================================================
print("\n--- 2. SCHEMA DRIFT (columns not in migrations) ---")

# Check validation_rules columns
cur.execute("""
    SELECT column_name, data_type, is_nullable, column_default
    FROM information_schema.columns 
    WHERE table_schema = 'leverage' AND table_name = 'validation_rules'
    ORDER BY ordinal_position
""")
vr_columns = cur.fetchall()
print(f"  validation_rules has {len(vr_columns)} columns")

# Columns that were added ad-hoc (not in original migration)
adhoc_columns = ["citation_id", "sub_specialization_type", "jurisdiction_code"]
for col in adhoc_columns:
    found = any(c[0] == col for c in vr_columns)
    if found:
        col_info = [c for c in vr_columns if c[0] == col][0]
        add_issue("SCHEMA_DRIFT", "warning", f"Column '{col}' ({col_info[1]}) was added ad-hoc, not in Alembic migrations")

# Check type changes
type_issues = [
    ("validation_rules", "citation_id", "integer", "Was VARCHAR, changed to INTEGER ad-hoc"),
    ("legal_sources", "id", "integer", "Was UUID, changed to INTEGER ad-hoc"),
    ("rule_citations", "legal_source_id", "integer", "Was VARCHAR, changed to INTEGER ad-hoc"),
    ("rule_citations", "citation_id", "integer", "Was VARCHAR, changed to INTEGER ad-hoc"),
]
for table, col, expected_type, desc in type_issues:
    cur.execute(f"""
        SELECT data_type FROM information_schema.columns 
        WHERE table_schema = 'leverage' AND table_name = '{table}' AND column_name = '{col}'
    """)
    result = cur.fetchone()
    if result and result[0] != expected_type:
        add_issue("SCHEMA_DRIFT", "critical", f"{table}.{col} is {result[0]}, expected {expected_type}. {desc}")

# ============================================================================
# 3. DATA QUALITY: TYPOS AND NAMING ISSUES
# ============================================================================
print("\n--- 3. DATA QUALITY: TYPOS AND NAMING ISSUES ---")

# Check for "Idabama" typo
cur.execute("SELECT COUNT(*) FROM leverage.legal_sources WHERE name LIKE '%Idabama%'")
idabama_count = cur.fetchone()[0]
if idabama_count > 0:
    cur.execute("SELECT id, name FROM leverage.legal_sources WHERE name LIKE '%Idabama%'")
    for id_, name in cur.fetchall():
        add_issue("DATA_QUALITY", "critical", f"Typo 'Idabama' in legal_sources id={id_}: '{name}'")

# Check for double state name pattern ("Idaho Idaho", "Indiana Indiana", etc.)
cur.execute("""
    SELECT jurisdiction_state, COUNT(*) FROM leverage.legal_sources
    WHERE name LIKE CONCAT(jurisdiction_state, ' ', jurisdiction_state, '%')
    GROUP BY jurisdiction_state
""")
double_state = cur.fetchall()
for state, count in double_state:
    add_issue("DATA_QUALITY", "warning", f"Double state name '{state} {state}' appears {count} times in legal_sources")

# Check for duplicate state prefix in validation_rules rule_name
cur.execute("""
    SELECT rule_name FROM leverage.validation_rules
    WHERE rule_name LIKE '%Idabama%' OR rule_name LIKE '%IdahoIdaho%'
    LIMIT 10
""")
bad_rules = cur.fetchall()
for rule in bad_rules:
    add_issue("DATA_QUALITY", "critical", f"Typo in rule_name: '{rule[0]}'")

# ============================================================================
# 4. DATA QUALITY: WORKERS' COMPENSATION QUOTE ESCAPING
# ============================================================================
print("\n--- 4. DATA QUALITY: QUOTE ESCAPING ---")

# Check for unescaped single quotes in validator_config JSONB
cur.execute("""
    SELECT COUNT(*) FROM leverage.validation_rules 
    WHERE validator_config::text LIKE '%Workers'' Compensation%'
""")
escaped_count = cur.fetchone()[0]
print(f"  Properly escaped Workers' Compensation: {escaped_count}")

# Check workers_compensation rules count
try:
    cur.execute("SELECT COUNT(*) FROM leverage.validation_rules WHERE specialization = 'workers_compensation' AND validator_config IS NOT NULL")
    wc_count = cur.fetchone()[0]
    print(f"  workers_compensation rules with config: {wc_count}")
except Exception as e:
    add_issue("DATA_QUALITY", "critical", f"Cannot query workers_compensation rules: {e}")
    conn.rollback()

# ============================================================================
# 5. DATA COVERAGE: STATES WITH RULES
# ============================================================================
print("\n--- 5. DATA COVERAGE: STATES WITH RULES ---")

cur.execute("""
    SELECT jurisdiction_state, COUNT(*) as rule_count,
           COUNT(DISTINCT specialization) as specializations,
           COUNT(DISTINCT practice_area) as practice_areas
    FROM leverage.validation_rules
    WHERE is_active = true
    GROUP BY jurisdiction_state
    ORDER BY rule_count DESC
""")
state_rules = cur.fetchall()
print(f"  States with active rules: {len(state_rules)}")

# Check for states with very few rules (potential incomplete seed)
low_rule_states = [(s, c, sp, pa) for s, c, sp, pa in state_rules if c < 5]
for state, count, specs, areas in low_rule_states:
    add_issue("DATA_COVERAGE", "warning", f"State {state} has only {count} active rules ({specs} specializations)")

# Check for states missing SOL rules
cur.execute("""
    SELECT jurisdiction_state FROM leverage.validation_rules
    WHERE validator_config::text LIKE '%primary_state_sol%'
    AND is_active = true
""")
sol_states = set(r[0] for r in cur.fetchall())
all_states = set(r[0] for r in state_rules)
missing_sol = all_states - sol_states
if missing_sol:
    add_issue("DATA_COVERAGE", "warning", f"States missing primary SOL rules: {sorted(missing_sol)}")

# ============================================================================
# 6. RULE CITATIONS CHECK
# ============================================================================
print("\n--- 6. RULE CITATIONS ---")

cur.execute("SELECT COUNT(*) FROM leverage.rule_citations")
rc_count = cur.fetchone()[0]
print(f"  Total rule_citations: {rc_count}")

# Check for NULL rule_name (county seed files don't include them)
cur.execute("SELECT COUNT(*) FROM leverage.rule_citations WHERE rule_name IS NULL")
null_rule_name = cur.fetchone()[0]
if null_rule_name > 0:
    add_issue("DATA_QUALITY", "warning", f"{null_rule_name} rule_citations have NULL rule_name (county seed files)")

# Check for orphan citations (rule_name that doesn't exist in validation_rules)
cur.execute("""
    SELECT DISTINCT rc.rule_name 
    FROM leverage.rule_citations rc
    WHERE rc.rule_name IS NOT NULL
    AND rc.rule_name NOT IN (SELECT vr.rule_name FROM leverage.validation_rules vr)
    LIMIT 20
""")
orphan_rules = cur.fetchall()
for rule in orphan_rules:
    add_issue("DATA_QUALITY", "warning", f"Orphan citation: rule_name '{rule[0]}' not found in validation_rules")

# ============================================================================
# 7. LEGAL SOURCES CHECK
# ============================================================================
print("\n--- 7. LEGAL SOURCES ---")

cur.execute("SELECT COUNT(*) FROM leverage.legal_sources")
ls_count = cur.fetchone()[0]
print(f"  Total legal_sources: {ls_count}")

# Check for duplicate legal sources
cur.execute("""
    SELECT jurisdiction_state, name, COUNT(*) 
    FROM leverage.legal_sources
    GROUP BY jurisdiction_state, name
    HAVING COUNT(*) > 1
    LIMIT 10
""")
duplicates = cur.fetchall()
for state, name, count in duplicates:
    add_issue("DATA_QUALITY", "critical", f"Duplicate legal_source: {state}/{name} appears {count} times")

# ============================================================================
# 8. UNIQUE CONSTRAINTS CHECK
# ============================================================================
print("\n--- 8. UNIQUE CONSTRAINTS AND INDEXES ---")

cur.execute("""
    SELECT indexname, indexdef FROM pg_indexes 
    WHERE schemaname = 'leverage'
    ORDER BY tablename, indexname
""")
indexes = cur.fetchall()
print(f"  Total indexes in leverage schema: {len(indexes)}")

# Check for the unique_active_state_sol constraint
cur.execute("""
    SELECT constraint_name FROM information_schema.table_constraints 
    WHERE table_schema = 'leverage' AND table_name = 'validation_rules'
    AND constraint_name = 'unique_active_state_sol'
""")
has_sol_constraint = cur.fetchone()
if has_sol_constraint:
    print("  unique_active_state_sol constraint exists")
else:
    add_issue("SCHEMA_DRIFT", "warning", "unique_active_state_sol constraint added ad-hoc, not in Alembic migrations")

# ============================================================================
# 9. FOREIGN KEY CONSISTENCY
# ============================================================================
print("\n--- 9. FOREIGN KEY CONSISTENCY ---")

# Check that all legal_source_ids in rule_citations point to valid legal_sources
cur.execute("""
    SELECT COUNT(*) FROM leverage.rule_citations rc
    WHERE rc.legal_source_id IS NOT NULL
    AND rc.legal_source_id NOT IN (SELECT ls.id FROM leverage.legal_sources ls)
""")
orphan_fk = cur.fetchone()[0]
if orphan_fk > 0:
    add_issue("DATA_QUALITY", "critical", f"{orphan_fk} rule_citations have legal_source_id that doesn't exist in legal_sources")

# ============================================================================
# 10. LEVERAGE SETTLEMENT WINDOWS CHECK
# ============================================================================
print("\n--- 10. SETTLEMENT WINDOWS ---")

cur.execute("SELECT COUNT(*) FROM leverage.leverage_settlement_windows")
sw_count = cur.fetchone()[0]
print(f"  Total settlement_windows: {sw_count}")

cur.execute("SELECT COUNT(DISTINCT state) FROM leverage.leverage_settlement_windows")
sw_states = cur.fetchone()[0]
print(f"  States covered: {sw_states}")

# Check settlement windows per incident type
cur.execute("SELECT incident_type, COUNT(DISTINCT state) FROM leverage.leverage_settlement_windows GROUP BY incident_type ORDER BY incident_type")
sw_by_type = cur.fetchall()
for itype, sc in sw_by_type:
    print(f"  {itype}: {sc} states")
    if sc < 50:
        add_issue("DATA_COVERAGE", "warning", f"Settlement windows for '{itype}' covers only {sc} states")

# ============================================================================
# 11. VALUATION MULTIPLIERS CHECK
# ============================================================================
print("\n--- 11. VALUATION MULTIPLIERS ---")

cur.execute("SELECT COUNT(*) FROM leverage.leverage_valuation_multipliers")
vm_count = cur.fetchone()[0]
print(f"  Total valuation_multipliers: {vm_count}")

# Should be 50 (one per state + DC)
if vm_count < 50:
    add_issue("DATA_COVERAGE", "critical", f"Only {vm_count} valuation multipliers (expected 50 states + DC)")
elif vm_count == 50:
    print("  OK: 50 valuation multipliers (all states + DC)")
else:
    print(f"  OK: {vm_count} valuation multipliers")

# Check for missing states
cur.execute("SELECT state FROM leverage.leverage_valuation_multipliers ORDER BY state")
vm_states = set(r[0] for r in cur.fetchall())
all_us_states = {'AL','AK','AZ','AR','CA','CO','CT','DE','DC','FL','GA','HI','ID','IL','IN','IA','KS','KY','LA','ME','MD','MA','MI','MN','MS','MO','MT','NE','NV','NH','NJ','NM','NY','NC','ND','OH','OK','OR','PA','RI','SC','SD','TN','TX','UT','VT','VA','WA','WV','WI','WY'}
missing = all_us_states - vm_states
if missing:
    add_issue("DATA_COVERAGE", "critical", f"Missing valuation multipliers for: {sorted(missing)}")

# ============================================================================
# 12. DOUBLE STATE NAMES CHECK
# ============================================================================
print("\n--- 12. DOUBLE STATE NAMES IN legal_sources ---")

# Find all legal_sources where name starts with state repeated
cur.execute("""
    SELECT jurisdiction_state, name FROM leverage.legal_sources
    WHERE name LIKE CONCAT(jurisdiction_state, ' %', jurisdiction_state, '%')
    ORDER BY jurisdiction_state, name
""")
double_names = cur.fetchall()
for state, name in double_names:
    add_issue("DATA_QUALITY", "warning", f"Double state name: '{name}' (state={state})")

# ============================================================================
# 13. ALEMBIC MIGRATION SYNC CHECK
# ============================================================================
print("\n--- 13. ALEMBIC vs LIVE SCHEMA SYNC ---")

# Check if Alembic can reach head
import subprocess
try:
    result = subprocess.run(['alembic', 'current'], capture_output=True, text=True, cwd="c:\\Users\\yasha\\OneDrive\\Documents\\TrueVow\\Cursor\\TrueVow_Tenant_LEVERAGE_Service")
    print(f"  Alembic current: {result.stdout.strip()[:100]}")
except Exception as e:
    print(f"  Alembic check skipped: {e}")
    add_issue("SCHEMA_DRIFT", "warning", "Could not verify Alembic migration state")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 70)
print("AUDIT SUMMARY")
print("=" * 70)

critical = [i for i in issues if i["severity"] == "critical"]
warning = [i for i in issues if i["severity"] == "warning"]
info = [i for i in issues if i["severity"] == "info"]

print(f"\n  CRITICAL issues: {len(critical)}")
for i in critical:
    print(f"    - {i['category']}: {i['description']}")

print(f"\n  WARNING issues: {len(warning)}")
for i in warning:
    print(f"    - {i['category']}: {i['description']}")

print(f"\n  INFO items: {len(info)}")
for i in info:
    print(f"    - {i['category']}: {i['description']}")

print(f"\n  Total issues found: {len(issues)}")

conn.close()

# Write issues to file for follow-up
with open("logs/seed_audit_results.json", "w") as f:
    json.dump(issues, f, indent=2)
print(f"\n  Full results saved to: logs/seed_audit_results.json")