# DRAFT Service - Tenant App Integration Script
# Copies Customer Portal UI to Tenant Application

Write-Host "========================================"
Write-Host "DRAFT Service - Tenant App Integration"
Write-Host "========================================"
Write-Host ""

$draftServicePath = $PSScriptRoot + "\.."
$tenantAppPath = $draftServicePath + "\..\2025-TrueVow-Tenant-Application"

# Check if Tenant App directory exists
if (-not (Test-Path $tenantAppPath)) {
    Write-Host "[ERROR] Tenant App directory not found: $tenantAppPath" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please ensure the Tenant App repo is in the same parent directory as DRAFT service."
    Write-Host "Expected location: $tenantAppPath"
    exit 1
}

Write-Host "[INFO] Source: $draftServicePath\web\draft" -ForegroundColor Cyan
Write-Host "[INFO] Destination: $tenantAppPath\web\draft" -ForegroundColor Cyan
Write-Host ""

# Create destination directory if it doesn't exist
$destinationPath = "$tenantAppPath\web\draft"
if (-not (Test-Path "$tenantAppPath\web")) {
    New-Item -ItemType Directory -Path "$tenantAppPath\web" -Force | Out-Null
    Write-Host "[INFO] Created web directory in Tenant App" -ForegroundColor Green
}

# Copy files
Write-Host "[INFO] Copying Customer Portal UI files..." -ForegroundColor Yellow

$filesToCopy = @(
    "index.html",
    "styles.css",
    "app.js",
    "draft-client.js",
    "validation-engine.js",
    "README.md"
)

$sourcePath = "$draftServicePath\web\draft"
$copiedCount = 0

foreach ($file in $filesToCopy) {
    $sourceFile = "$sourcePath\$file"
    $destFile = "$destinationPath\$file"
    
    if (Test-Path $sourceFile) {
        Copy-Item -Path $sourceFile -Destination $destFile -Force
        Write-Host "  [OK] Copied $file" -ForegroundColor Green
        $copiedCount++
    } else {
        Write-Host "  [WARN] File not found: $file" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "[SUCCESS] Copied $copiedCount files to Tenant App" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:"
Write-Host "1. Navigate to Tenant App: cd $tenantAppPath"
Write-Host "2. Follow integration guide: docs/INTEGRATION_GUIDE_TENANT_APP.md"
Write-Host "3. Configure API endpoints in web/draft/draft-client.js"
Write-Host "4. Add routing in Tenant App"
Write-Host "5. Test integration"
Write-Host ""
Write-Host "========================================"
