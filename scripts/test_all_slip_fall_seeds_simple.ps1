# =====================================================
# Test All 50 States Slip Fall Seed Files - Simple Version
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
            Write-Host "  SUCCESS" -ForegroundColor Green
            $success++
        } else {
            Write-Host "  FAILED" -ForegroundColor Red
            Write-Host "  Error: $psqlOutput" -ForegroundColor Red
            $failed++
            $errors += @{File=$fileName; Error=$psqlOutput}
        }
    } catch {
        Write-Host "  EXCEPTION: $_" -ForegroundColor Red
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

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "TEST COMPLETE" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
