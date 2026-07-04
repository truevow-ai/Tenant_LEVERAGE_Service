# Fix all slip & fall seed files:
# Remove 'sub_specialization_type' and 'jurisdiction_code' from INSERT column lists
# and their corresponding VALUES positions.
# Handles both compact single-line format and verbose multi-line format.

$DB = "postgresql://postgres.flhnyyreaxkmwmexchla@aws-1-us-east-1.pooler.supabase.com:6543/postgres"
$env:PGPASSWORD = "Intakely@786"

$states = @('ga','hi','ia','id','il','in','ks','ky','la','ma','md','me','mi',
            'mn','mo','ms','mt','nc','nd','ne','nh','nj','nm','nv','ny','oh',
            'ok','or','pa','ri','sc','sd','tn','tx','ut','va','vt','wa','wi','wv','wy')

foreach ($s in $states) {
    $file = "database\seeds\seed_${s}_slip_fall_rules.sql"
    $content = Get-Content $file -Raw -Encoding UTF8

    # -----------------------------------------------------------------------
    # COLUMN LIST FIXES
    # -----------------------------------------------------------------------

    # Single-line column list: remove ', sub_specialization_type' from list
    $content = $content -replace ', sub_specialization_type', ''

    # Single-line column list: remove ', jurisdiction_code' from list
    $content = $content -replace ', jurisdiction_code', ''

    # Multi-line column list: remove whole line '    sub_specialization_type,'
    $content = $content -replace '(?m)^[ \t]+sub_specialization_type,[ \t]*\r?\n', ''

    # Multi-line column list: remove whole line '    jurisdiction_code,'
    $content = $content -replace '(?m)^[ \t]+jurisdiction_code,[ \t]*\r?\n', ''

    # -----------------------------------------------------------------------
    # VALUES FIXES - SINGLE-LINE FORMAT
    # Remove 'premises_liability' and duplicate state code in compact VALUES lines
    # Pattern: 'slip_fall', 'premises_liability', 'complaint', 'state', 'XX', 'XX',
    # Result:  'slip_fall', 'complaint', 'state', 'XX',
    # -----------------------------------------------------------------------
    $content = $content -replace "'slip_fall', 'premises_liability', 'complaint', 'state', '([A-Z]{2})', '[A-Z]{2}',", "'slip_fall', 'complaint', 'state', '`$1',"

    # -----------------------------------------------------------------------
    # VALUES FIXES - MULTI-LINE FORMAT
    # Remove standalone 'premises_liability', lines (the sub_specialization_type value)
    # These appear as:    'premises_liability',   on their own line
    # -----------------------------------------------------------------------
    $content = $content -replace "(?m)^[ \t]+'premises_liability',[ \t]*\r?\n", ''

    # Multi-line: remove duplicate state code line (first of two consecutive state code lines)
    # Pattern: 'state',\n    'XX',\n    'XX', -> 'state',\n    'XX',
    $content = $content -replace "(?ms)('state',\r?\n[ \t]+)('[A-Z]{2}',\r?\n)([ \t]+)'[A-Z]{2}',", "`$1`$2"

    # Trim trailing whitespace on removed-line artifacts
    $content = $content -replace '(?m)^[ \t]+\r?\n', "`n"

    # Write fixed content back
    [System.IO.File]::WriteAllText((Resolve-Path $file), $content, [System.Text.Encoding]::UTF8)
    Write-Host "Fixed: $s"
}

Write-Host ""
Write-Host "All files patched. Running seeds..."
Write-Host ""

# Now re-run all seeds with ON_ERROR_STOP to catch any remaining errors
$ok = 0
$fail = 0
$failures = @()

foreach ($s in $states) {
    $f = "database\seeds\seed_${s}_slip_fall_rules.sql"
    $output = psql $DB --no-psqlrc -v ON_ERROR_STOP=1 -f $f 2>&1
    if ($LASTEXITCODE -eq 0) {
        $ok++
        Write-Host "SEEDED: $s"
    } else {
        $fail++
        $failures += @{state=$s; error=$output}
        Write-Host "FAILED: $s"
        Write-Host ($output | Out-String)
    }
}

Write-Host ""
Write-Host "======================================="
Write-Host "SEED RESULT: $ok seeded, $fail failed"
Write-Host "======================================="

if ($failures.Count -gt 0) {
    Write-Host ""
    Write-Host "FAILURES:"
    foreach ($f in $failures) {
        Write-Host "  $($f.state): $($f.error)"
    }
}

Write-Host ""
Write-Host "DB Verification:"
psql $DB --no-psqlrc -P pager=off -c "SELECT COUNT(DISTINCT jurisdiction_state) as states_in_db, COUNT(*) as total_rules FROM draft.validation_rules WHERE rule_name LIKE '%-SLIP-FALL-%';"
