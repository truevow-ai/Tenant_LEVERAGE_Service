# Targeted fix for NC, ND, NM, NY seed files.
# These files have 'jurisdiction_code' at the START of a multi-column line,
# and 'premises_liability' at the END of a VALUES line.
# Different pattern from compact files that were already fixed.

$DB = "postgresql://postgres.flhnyyreaxkmwmexchla@aws-1-us-east-1.pooler.supabase.com:6543/postgres"
$env:PGPASSWORD = "Intakely@786"

$states = @('nc', 'nd', 'nm', 'ny')

foreach ($s in $states) {
    $file = "database\seeds\seed_${s}_slip_fall_rules.sql"
    $content = Get-Content $file -Raw -Encoding UTF8

    # FIX 1: Column list - remove 'jurisdiction_code, ' from the START of a shared line
    # Line looks like: '    jurisdiction_code, jurisdiction_state, validator_config,...'
    # Pattern: ^(spaces)jurisdiction_code, -> $1 (remove 'jurisdiction_code, ' keeping indent + rest)
    $content = $content -replace '(?m)^([ \t]+)jurisdiction_code, ', '$1'

    # FIX 2: VALUES - remove ', 'premises_liability'' after 'slip_fall' on VALUES lines
    # Line looks like: '    'content_check', 'personal_injury', 'slip_fall', 'premises_liability','
    # No end-of-line anchor to avoid \r\n issues on Windows; 'slip_fall' guard is sufficient
    $content = $content -replace "('slip_fall'), 'premises_liability',", '$1,'

    # FIX 3: VALUES - remove duplicate state code on same line
    # Pattern: 'state', 'XX', 'XX', -> 'state', 'XX',
    $content = $content -replace "'state', '([A-Z]{2})', '[A-Z]{2}',", "'state', '`$1',"

    [System.IO.File]::WriteAllText((Resolve-Path $file), $content, [System.Text.Encoding]::UTF8)
    Write-Host "Fixed: $s"
}

Write-Host ""
Write-Host "Seeding NC, ND, NM, NY..."
Write-Host ""

$ok = 0
$fail = 0

foreach ($s in $states) {
    $f = "database\seeds\seed_${s}_slip_fall_rules.sql"
    $output = psql $DB --no-psqlrc -v ON_ERROR_STOP=1 -f $f 2>&1
    if ($LASTEXITCODE -eq 0) {
        $ok++
        Write-Host "SEEDED: $s"
    } else {
        $fail++
        Write-Host "FAILED: $s"
        Write-Host ($output | Out-String)
    }
}

Write-Host ""
Write-Host "======================================="
Write-Host "RESULT: $ok seeded, $fail failed"
Write-Host "======================================="

Write-Host ""
Write-Host "Final DB count:"
psql $DB --no-psqlrc -P pager=off -c "SELECT COUNT(DISTINCT jurisdiction_state) as states_in_db, COUNT(*) as total_rules FROM draft.validation_rules WHERE rule_name LIKE '%-SLIP-FALL-%';"
