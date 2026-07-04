# Apply Car Accident Seed Files to Database via stdin piping (not -f flag)
# Uses stdin piping which correctly captures psql output

$DB = "postgresql://postgres.flhnyyreaxkmwmexchla:Intakely%40786@aws-1-us-east-1.pooler.supabase.com:5432/postgres"

$States = @(
    "ak","al","ar","az","ca","co","ct","de","fl","ga",
    "hi","ia","id","il","in","ks","ky","la","ma","md",
    "me","mi","mn","mo","ms","mt","nc","nd","ne","nh",
    "nj","nm","nv","ny","oh","ok","or","pa","ri","sc",
    "sd","tn","tx","ut","va","vt","wa","wi","wv","wy"
)

$logDir = "logs"
New-Item -ItemType Directory -Path $logDir -Force | Out-Null
$logFile = "$logDir\car_accident_seeds_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"

$totalSuccess = 0
$totalFail = 0

foreach ($st in $States) {
    $seedFile = "database\seeds\seed_${st}_car_accident_rules.sql"
    
    if (!(Test-Path $seedFile)) {
        Write-Host "SKIP: $seedFile not found" -ForegroundColor Yellow
        $totalFail++
        continue
    }
    
    # Use stdin piping - this is what works with psql on this system
    $sqlContent = Get-Content $seedFile -Raw
    $result = $sqlContent | psql "$DB" 2>&1
    
    if ($result -match "ERROR" -or $result -match "FATAL") {
        Write-Host "FAIL: $st - $result" -ForegroundColor Red
        Add-Content -Path $logFile -Value "FAIL: $st`n$result`n"
        $totalFail++
    } else {
        Write-Host "OK: $st - $result" -ForegroundColor Green
        Add-Content -Path $logFile -Value "SUCCESS: $st - $result"
        $totalSuccess++
    }
}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "CAR ACCIDENT SEED SUMMARY" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Total Success: $totalSuccess / 50"
Write-Host "Total Failed:  $totalFail / 50"
Write-Host "Log: $logFile"
