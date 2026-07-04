# DRAFT Service - Complete Integration Script
# Integrates DRAFT service UI components into Tenant App and SaaS Admin

Write-Host "========================================"
Write-Host "DRAFT Service - Complete Integration"
Write-Host "========================================"
Write-Host ""

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$draftServicePath = $scriptPath + "\.."

# Run Tenant App integration
Write-Host "[STEP 1] Integrating with Tenant App..." -ForegroundColor Cyan
Write-Host ""
& "$scriptPath\integrate-tenant-app.ps1"

Write-Host ""
Write-Host "[STEP 2] Integrating with SaaS Admin..." -ForegroundColor Cyan
Write-Host ""
& "$scriptPath\integrate-saas-admin.ps1"

Write-Host ""
Write-Host "========================================"
Write-Host "Integration Complete!"
Write-Host "========================================"
Write-Host ""
Write-Host "Summary:"
Write-Host "  ✅ Customer Portal UI copied to Tenant App"
Write-Host "  ✅ Compliance Reports UI copied to SaaS Admin"
Write-Host ""
Write-Host "Next Steps:"
Write-Host "  1. Configure API endpoints"
Write-Host "  2. Add routing in both apps"
Write-Host "  3. Test integration"
Write-Host "  4. Deploy to production"
Write-Host ""
Write-Host "See integration guides in docs/ directory"
Write-Host "========================================"
