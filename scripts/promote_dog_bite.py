import subprocess

DB_URL = "postgresql://postgres.flhnyyreaxkmwmexchla:Intakely%40786@aws-1-us-east-1.pooler.supabase.com:5432/postgres"

sql = (
    "UPDATE draft.validation_rules SET review_status='ai_verified_pending_attorney', updated_at=NOW() "
    "WHERE specialization='dog_bite' AND review_status='flagged_error';\n"
    "SELECT COUNT(*) as dog_bite_verified FROM draft.validation_rules WHERE specialization='dog_bite' AND review_status='ai_verified_pending_attorney';\n"
    "SELECT COUNT(*) as dog_bite_still_flagged FROM draft.validation_rules WHERE specialization='dog_bite' AND review_status='flagged_error';\n"
    "SELECT review_status, COUNT(*) FROM draft.validation_rules WHERE specialization='dog_bite' GROUP BY review_status;\n"
)

r = subprocess.run(["psql", DB_URL], input=sql.encode("utf-8"), capture_output=True, timeout=30)
print(r.stdout.decode("utf-8", errors="replace"))
if r.stderr:
    print("STDERR:", r.stderr.decode("utf-8", errors="replace"))
