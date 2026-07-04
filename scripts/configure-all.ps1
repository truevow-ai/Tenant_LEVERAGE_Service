# DRAFT Service - Complete Configuration Script
# Configures API endpoints and routing for both Tenant App and SaaS Admin

Write-Host "========================================"
Write-Host "DRAFT Service - Complete Configuration"
Write-Host "========================================"
Write-Host ""

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path

# Configure Tenant App
Write-Host "[STEP 1] Configuring Tenant App..." -ForegroundColor Cyan
Write-Host ""
& "$scriptPath\configure-tenant-app.ps1"

Write-Host ""
Write-Host "[STEP 2] Configuring SaaS Admin..." -ForegroundColor Cyan
Write-Host ""
& "$scriptPath\configure-saas-admin.ps1"

Write-Host ""
Write-Host "========================================"
Write-Host "Configuration Complete!"
Write-Host "========================================"
Write-Host ""
Write-Host "Summary:"
Write-Host "  ✅ Tenant App API endpoints configured"
Write-Host "  ✅ Tenant App routing created"
Write-Host "  ✅ SaaS Admin API configuration created"
Write-Host ""
Write-Host "Next Steps:"
Write-Host "  1. Add routing to Tenant App main.py"
Write-Host "  2. Update SaaS Admin compliance page to use API config"
Write-Host "  3. Set environment variables"
Write-Host "  4. Run integration tests"
Write-Host ""
Write-Host "See configuration files in config/ directory"
Write-Host "========================================"
