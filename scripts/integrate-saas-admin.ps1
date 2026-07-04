# DRAFT Service - SaaS Admin Integration Script
# Copies Compliance Reports UI to SaaS Administration

Write-Host "========================================"
Write-Host "DRAFT Service - SaaS Admin Integration"
Write-Host "========================================"
Write-Host ""

$draftServicePath = $PSScriptRoot + "\.."
$saasAdminPath = $draftServicePath + "\..\2025-TrueVow-SaaS-Administration"

# Check if SaaS Admin directory exists
if (-not (Test-Path $saasAdminPath)) {
    Write-Host "[ERROR] SaaS Admin directory not found: $saasAdminPath" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please ensure the SaaS Admin repo is in the same parent directory as DRAFT service."
    Write-Host "Expected location: $saasAdminPath"
    exit 1
}

Write-Host "[INFO] Source: $draftServicePath\web\saas-admin\compliance-reports-page.tsx" -ForegroundColor Cyan
Write-Host "[INFO] Destination: $saasAdminPath\app\(dashboard)\draft\compliance\page.tsx" -ForegroundColor Cyan
Write-Host ""

# Create destination directory if it doesn't exist
$destinationDir = "$saasAdminPath\app\(dashboard)\draft\compliance"
if (-not (Test-Path $destinationDir)) {
    New-Item -ItemType Directory -Path $destinationDir -Force -Recurse | Out-Null
    Write-Host "[INFO] Created compliance directory in SaaS Admin" -ForegroundColor Green
}

# Copy file
$sourceFile = "$draftServicePath\web\saas-admin\compliance-reports-page.tsx"
$destFile = "$destinationDir\page.tsx"

if (Test-Path $sourceFile) {
    Copy-Item -Path $sourceFile -Destination $destFile -Force
    Write-Host "[SUCCESS] Copied compliance-reports-page.tsx to SaaS Admin" -ForegroundColor Green
    Write-Host "  Destination: $destFile" -ForegroundColor Cyan
} else {
    Write-Host "[ERROR] Source file not found: $sourceFile" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Next Steps:"
Write-Host "1. Navigate to SaaS Admin: cd $saasAdminPath"
Write-Host "2. Verify UI component dependencies (Card, Button, Badge, Progress)"
Write-Host "3. Test API endpoints: /api/admin/draft/compliance/reports"
Write-Host "4. Follow integration guide: docs/SAAS_ADMIN_COMPLIANCE_UI_GUIDE.md"
Write-Host "5. Test report generation"
Write-Host ""
Write-Host "========================================"
