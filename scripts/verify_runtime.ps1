# Runtime Verification for TrueVow DRAFT Service
# Ensures DATABASE_URL is set, starts server, and hits /health and /api/v1/health.
# Loads .env.local if present so DATABASE_URL / TENANT_APP_DATABASE_URL is available.

$ErrorActionPreference = "Stop"
$scriptRoot = $PSScriptRoot
$envPath = Join-Path (Join-Path $scriptRoot "..") ".env.local"
if (Test-Path $envPath) {
    Get-Content $envPath | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            $k = $matches[1].Trim()
            $v = $matches[2].Trim().Trim('"').Trim("'")
            Set-Item -Path "Env:$k" -Value $v
        }
    }
}
if (-not $env:DATABASE_URL) {
    $env:DATABASE_URL = $env:TEST_DATABASE_URL
}
if (-not $env:DATABASE_URL) {
    $env:DATABASE_URL = $env:TENANT_APP_DATABASE_URL
}
if (-not $env:DATABASE_URL) {
    Write-Host "Set DATABASE_URL or run .\scripts\setup_test_db.ps1 first." -ForegroundColor Red
    exit 1
}

Write-Host "Starting server in background..." -ForegroundColor Cyan
$job = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    $env:DATABASE_URL = $using:env:DATABASE_URL
    python -m uvicorn app.main:app --host 127.0.0.1 --port 8003
}
Start-Sleep -Seconds 5
try {
    Write-Host "GET /health" -ForegroundColor Cyan
    $r1 = Invoke-RestMethod -Uri "http://127.0.0.1:8003/health" -Method Get
    Write-Host "  status: $($r1.status)" -ForegroundColor Green
    Write-Host "GET /api/v1/health" -ForegroundColor Cyan
    $r2 = Invoke-RestMethod -Uri "http://127.0.0.1:8003/api/v1/health" -Method Get
    Write-Host "  status: $($r2.status)" -ForegroundColor Green
    Write-Host "Runtime verification PASSED." -ForegroundColor Green
} catch {
    Write-Host "Runtime verification failed: $_" -ForegroundColor Red
} finally {
    Stop-Job $job
    Remove-Job $job
}
