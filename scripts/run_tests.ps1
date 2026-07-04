# TrueVow DRAFT Service - Test Runner Script
# Purpose: Run pytest with proper environment configuration

# Load environment variables from .env.local
if (Test-Path ".env.local") {
    Get-Content ".env.local" | ForEach-Object {
        if ($_ -match '^([^=]+)=(.*)$') {
            $name = $matches[1].Trim()
            $value = $matches[2].Trim()
            # Remove quotes if present
            $value = $value -replace '^"(.*)"$', '$1'
            $value = $value -replace "^'(.*)'$", '$1'
            [System.Environment]::SetEnvironmentVariable($name, $value, [System.EnvironmentVariableTarget]::Process)
        }
    }
}

# Set DATABASE_URL from TENANT_APP_DATABASE_URL if available
if ([string]::IsNullOrEmpty($env:DATABASE_URL) -and -not [string]::IsNullOrEmpty($env:TENANT_APP_DATABASE_URL)) {
    $env:DATABASE_URL = $env:TENANT_APP_DATABASE_URL
}

# Set SECRET_KEY from DRAFT_API_KEY if available
if ([string]::IsNullOrEmpty($env:SECRET_KEY) -and -not [string]::IsNullOrEmpty($env:DRAFT_API_KEY)) {
    $env:SECRET_KEY = $env:DRAFT_API_KEY
}

# Activate virtual environment
& .venv\Scripts\Activate.ps1

# Run pytest with arguments
Write-Host "Running tests with environment from .env.local..." -ForegroundColor Green
Write-Host "DATABASE_URL: $($env:DATABASE_URL.Substring(0, 40))..." -ForegroundColor Cyan

# Pass all script arguments to pytest
if ($args.Count -gt 0) {
    python -m pytest $args
} else {
    python -m pytest tests/ -v
}
