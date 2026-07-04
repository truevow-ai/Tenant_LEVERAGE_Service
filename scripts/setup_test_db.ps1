# Setup Test Database for TrueVow DRAFT Service
# Option A: If DATABASE_URL or TENANT_APP_DATABASE_URL is set (e.g. in .env.local), runs migrations only.
# Option B: If using local PostgreSQL, set PGPASSWORD (and optionally PGUSER, PGHOST, PGPORT) then run;
#           script creates truevow_draft_test and runs migrations.

$ErrorActionPreference = "Stop"
$TestDbName = "truevow_draft_test"
$DefaultUser = "postgres"
$DefaultHost = "localhost"
$DefaultPort = "5432"

# Load .env.local if present (simple key=value). Join-Path only takes 2 args in PowerShell 5.1
$envPath = Join-Path (Join-Path $PSScriptRoot "..") ".env.local"
if (Test-Path $envPath) {
    Get-Content $envPath | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            $k = $matches[1].Trim()
            $v = $matches[2].Trim().Trim('"').Trim("'")
            Set-Item -Path "Env:$k" -Value $v
        }
    }
}

# Prefer existing DATABASE_URL / TENANT_APP_DATABASE_URL (e.g. from .env.local)
$existingUrl = $env:DATABASE_URL
if (-not $existingUrl) { $existingUrl = $env:TENANT_APP_DATABASE_URL }
if ($existingUrl) {
    $env:DATABASE_URL = $existingUrl -replace '^postgres:', 'postgresql:'
    $env:TEST_DATABASE_URL = $env:DATABASE_URL
    Write-Host "Using existing DATABASE_URL from environment." -ForegroundColor Cyan
    Set-Location $PSScriptRoot\..
    Write-Host "Running Alembic migrations..." -ForegroundColor Cyan
    python -m alembic upgrade head
    if ($LASTEXITCODE -ne 0) { Write-Host "Alembic failed." -ForegroundColor Red; exit 1 }
    Write-Host "Migrations complete." -ForegroundColor Green
    exit 0
}

# Local PostgreSQL: use PGPASSWORD (required), PGUSER, PGHOST, PGPORT
$env:PGPASSWORD = if ($env:PGPASSWORD) { $env:PGPASSWORD } else { "postgres" }
$env:PGUSER = if ($env:PGUSER) { $env:PGUSER } else { $DefaultUser }
$env:PGHOST = if ($env:PGHOST) { $env:PGHOST } else { $DefaultHost }
$env:PGPORT = if ($env:PGPORT) { $env:PGPORT } else { $DefaultPort }

Write-Host "Creating test database: $TestDbName (if not exists)..." -ForegroundColor Cyan
Write-Host "Tip: If password fails, set PGPASSWORD first, e.g. `$env:PGPASSWORD = 'yourpassword'" -ForegroundColor Gray
$createResult = & psql -U $env:PGUSER -h $env:PGHOST -p $env:PGPORT -d postgres -c "CREATE DATABASE $TestDbName;" 2>&1
if ($LASTEXITCODE -ne 0 -and $createResult -notmatch "already exists") {
    Write-Host "Note: $createResult" -ForegroundColor Yellow
    Write-Host "Trying createdb..." -ForegroundColor Yellow
    & createdb -U $env:PGUSER -h $env:PGHOST -p $env:PGPORT $TestDbName 2>$null
}

$testUrl = "postgresql://$($env:PGUSER):$($env:PGPASSWORD)@$($env:PGHOST):$($env:PGPORT)/$TestDbName"
$env:DATABASE_URL = $testUrl
$env:TEST_DATABASE_URL = $testUrl
    Write-Host "Running Alembic migrations..." -ForegroundColor Cyan
    Set-Location $PSScriptRoot\..
    python -m alembic upgrade head
if ($LASTEXITCODE -ne 0) {
    Write-Host "Alembic failed. Ensure PostgreSQL is running and DATABASE_URL is set." -ForegroundColor Red
    exit 1
}
Write-Host "Test database setup complete. Use: `$env:DATABASE_URL = `"$testUrl`"" -ForegroundColor Green
