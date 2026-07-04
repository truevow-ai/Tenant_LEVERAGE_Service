"""
Apply car accident seed files to database via Python subprocess.
More reliable than PowerShell inline for large batches.
"""

import os
import subprocess
import sys

DB_URL = "postgresql://postgres.flhnyyreaxkmwmexchla:Intakely%40786@aws-1-us-east-1.pooler.supabase.com:5432/postgres"

STATES = [
    "ak","al","ar","az","ca","co","ct","de","fl","ga",
    "hi","ia","id","il","in","ks","ky","la","ma","md",
    "me","mi","mn","mo","ms","mt","nc","nd","ne","nh",
    "nj","nm","nv","ny","oh","ok","or","pa","ri","sc",
    "sd","tn","tx","ut","va","vt","wa","wi","wv","wy"
]

ok = 0
fail = 0
skipped = 0

for st in STATES:
    seed_file = os.path.join("database", "seeds", f"seed_{st}_car_accident_rules.sql")
    
    if not os.path.exists(seed_file):
        print(f"SKIP: {st} - seed file not found")
        skipped += 1
        continue
    
    with open(seed_file, "rb") as f:
        sql_bytes = f.read()
    
    result = subprocess.run(
        ["psql", DB_URL],
        input=sql_bytes,
        capture_output=True,
        timeout=30
    )
    
    output = (result.stdout.decode("utf-8", errors="replace") + result.stderr.decode("utf-8", errors="replace")).strip()
    
    if result.returncode != 0 or "ERROR" in output or "FATAL" in output:
        print(f"FAIL: {st.upper()} - {output}")
        fail += 1
    else:
        print(f"OK:   {st.upper()} - {output}")
        ok += 1

print(f"\n{'='*50}")
print(f"SUMMARY: {ok}/50 ok, {fail} fail, {skipped} skipped")
print(f"{'='*50}")
