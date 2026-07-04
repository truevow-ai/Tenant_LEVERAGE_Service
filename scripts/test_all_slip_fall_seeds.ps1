# =====================================================
# Test All 50 States Slip Fall Seed Files
# =====================================================

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Testing All 50 States Slip Fall Seeds" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Database configuration from .env.local
$DATABASE_URL = "postgresql://postgres.flhnyyreaxkmwmexchla:Intakely%40786@db.flhnyyreaxkmwmexchla.supabase.co:5432/postgres"
$DATABASE_NAME = "TrueVow-Tenant-Application"

Write-Host "Database: $DATABASE_NAME" -ForegroundColor Yellow
Write-Host ""

# Get all slip fall seed files
$seedFiles = Get-ChildItem -Path "database\seeds" -Filter "*slip_fall*.sql" | Sort-Object Name
$totalFiles = $seedFiles.Count

Write-Host "Found $totalFiles slip fall seed files" -ForegroundColor Green
Write-Host ""

# Track results
$success = 0
$failed = 0
$errors = @()

# Test each seed file
foreach ($file in $seedFiles) {
    $fileName = $file.Name
    Write-Host "Processing: $fileName" -ForegroundColor Cyan
    
    try {
        # Execute seed file using psql
        $psqlOutput = & psql $DATABASE_URL -f $file.FullName 2>&1
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  ✓ SUCCESS" -ForegroundColor Green
            $success++
        } else {
            Write-Host "  ✗ FAILED" -ForegroundColor Red
            Write-Host "  Error: $psqlOutput" -ForegroundColor Red
            $failed++
            $errors += @{File=$fileName; Error=$psqlOutput}
        }
    } catch {
        Write-Host "  ✗ EXCEPTION: $_" -ForegroundColor Red
        $failed++
        $errors += @{File=$fileName; Error=$_.Exception.Message}
    }
    
    Write-Host ""
}

# Summary
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "SEED EXECUTION SUMMARY" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Total Files: $totalFiles" -ForegroundColor White
Write-Host "Successful: $success" -ForegroundColor Green
Write-Host "Failed: $failed" -ForegroundColor $(if ($failed -eq 0) {"Green"} else {"Red"})
Write-Host ""

if ($failed -gt 0) {
    Write-Host "Failed Files:" -ForegroundColor Red
    foreach ($error in $errors) {
        Write-Host "  - $($error.File)" -ForegroundColor Red
    }
    Write-Host ""
}

# Verify data in database
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "VERIFYING DATA IN DATABASE" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

try {
    # Count total premises_liability rules
    $countQuery = "SELECT COUNT(*) FROM draft.validation_rules WHERE validator_config->>'sub_specialization_type' = 'premises_liability';"
    $totalCount = & psql $DATABASE_URL -t -c $countQuery
    Write-Host "Total premises_liability rules in DB: $totalCount" -ForegroundColor Green
    
    # Count by state
    $stateQuery = @"
SELECT 
    validator_config->>'jurisdiction_state' as state,
    COUNT(*) as rule_count
FROM draft.validation_rules 
WHERE validator_config->>'sub_specialization_type' = 'premises_liability'
GROUP BY validator_config->>'jurisdiction_state'
ORDER BY state;
"@
    
    Write-Host ""
    Write-Host "Rules by State:" -ForegroundColor Cyan
    & psql $DATABASE_URL -c $stateQuery
    
    # Check for states with less than 10 rules
    $incompleteQuery = @"
SELECT 
    validator_config->>'jurisdiction_state' as state,
    COUNT(*) as rule_count,
    CASE 
        WHEN COUNT(*) < 10 THEN 'INCOMPLETE'
        ELSE 'OK'
    END as status
FROM draft.validation_rules 
WHERE validator_config->>'sub_specialization_type' = 'premises_liability'
GROUP BY validator_config->>'jurisdiction_state'
HAVING COUNT(*) < 10
ORDER BY state;
"@
    
    Write-Host ""
    Write-Host "States with < 10 rules (INCOMPLETE):" -ForegroundColor Yellow
    $incomplete = & psql $DATABASE_URL -t -c $incompleteQuery
    if ([string]::IsNullOrWhiteSpace($incomplete)) {
        Write-Host "  None! All states have 10+ rules ✓" -ForegroundColor Green
    } else {
        Write-Host $incomplete -ForegroundColor Red
    }
    
    # Verify unique features
    $uniqueFeaturesQuery = @"
SELECT 
    validator_config->>'jurisdiction_state' as state,
    rule_name,
    validator_config->>'unique_feature' as unique_feature
FROM draft.validation_rules 
WHERE validator_config ? 'unique_feature'
ORDER BY state;
"@
    
    Write-Host ""
    Write-Host "Unique Features Documented:" -ForegroundColor Cyan
    & psql $DATABASE_URL -c $uniqueFeaturesQuery
    
} catch {
    Write-Host "Verification Error: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "TEST COMPLETE" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
