$env:PGPASSWORD = "Intakely@786"
$DB = "postgresql://postgres.flhnyyreaxkmwmexchla@aws-1-us-east-1.pooler.supabase.com:6543/postgres"

$states = @('ga','hi','ia','id','il','in','ks','ky','la','ma','md','me','mi','mn','mo','ms','mt','nc','nd','ne','nh','nj','nm','nv','ny','oh','ok','or','pa','ri','sc','sd','tn','tx','ut','va','vt','wa','wi','wv','wy')

$ok = 0
$fail = 0
$failures = @()

foreach ($s in $states) {
    $f = "database\seeds\seed_${s}_slip_fall_rules.sql"
    $output = psql $DB --no-psqlrc -f $f 2>&1
    if ($LASTEXITCODE -eq 0) {
        $ok++
        Write-Host "OK: $s"
    } else {
        $fail++
        $failures += "$s : $output"
        Write-Host "FAIL: $s"
        Write-Host $output
    }
}

Write-Host ""
Write-Host "==============================="
Write-Host "RESULT: $ok OK, $fail FAILED"
Write-Host "==============================="

if ($failures.Count -gt 0) {
    Write-Host "FAILURES:"
    $failures | ForEach-Object { Write-Host $_ }
}

# Final DB count
Write-Host ""
Write-Host "DB verification:"
psql $DB --no-psqlrc -P pager=off -c "SELECT COUNT(DISTINCT jurisdiction_state) as states_in_db, COUNT(*) as total_rules FROM draft.validation_rules WHERE rule_name LIKE '%-SLIP-FALL-%';"
