# DRAFT Service - Tenant App Configuration Script
# Configures API endpoints and routing in Tenant App

Write-Host "========================================"
Write-Host "DRAFT Service - Tenant App Configuration"
Write-Host "========================================"
Write-Host ""

$draftServicePath = $PSScriptRoot + "\.."
$tenantAppPath = $draftServicePath + "\..\2025-TrueVow-Tenant-Application"

if (-not (Test-Path $tenantAppPath)) {
    Write-Host "[ERROR] Tenant App directory not found: $tenantAppPath" -ForegroundColor Red
    exit 1
}

Write-Host "[INFO] Configuring Tenant App API endpoints..." -ForegroundColor Cyan

# Update draft-client.js with configuration
$draftClientPath = "$tenantAppPath\web\draft\draft-client.js"
if (Test-Path $draftClientPath) {
    $content = Get-Content $draftClientPath -Raw
    
    # Check if already configured
    if ($content -match "DRAFT_API_CONFIG") {
        Write-Host "[INFO] draft-client.js already configured" -ForegroundColor Yellow
    } else {
        # Add configuration at the top
        $configCode = @"
// DRAFT API Configuration
const DRAFT_API_CONFIG = {
    apiUrl: process.env.DRAFT_API_URL || window.DRAFT_API_URL || 'https://draft.truevow.law',
    getApiKey: function() {
        if (typeof getTenantDraftApiKey === 'function') {
            return getTenantDraftApiKey();
        }
        if (window.DRAFT_API_KEY) {
            return window.DRAFT_API_KEY;
        }
        if (typeof localStorage !== 'undefined') {
            return localStorage.getItem('draft_api_key');
        }
        return '';
    },
    getTenantId: function() {
        if (typeof getTenantId === 'function') {
            return getTenantId();
        }
        if (window.TENANT_ID) {
            return window.TENANT_ID;
        }
        if (typeof localStorage !== 'undefined') {
            return localStorage.getItem('tenant_id');
        }
        return 'default';
    }
};

"@
        
        # Update DraftClient constructor
        $content = $content -replace "this\.apiUrl = config\.apiUrl \|\| 'http://localhost:8003';", "this.apiUrl = config.apiUrl || DRAFT_API_CONFIG.apiUrl;"
        $content = $content -replace "this\.apiKey = config\.apiKey \|\| '';", "this.apiKey = config.apiKey || DRAFT_API_CONFIG.getApiKey();"
        
        # Prepend configuration
        $content = $configCode + $content
        
        Set-Content -Path $draftClientPath -Value $content
        Write-Host "[SUCCESS] Updated draft-client.js with API configuration" -ForegroundColor Green
    }
} else {
    Write-Host "[WARN] draft-client.js not found" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "[INFO] Creating routing configuration..." -ForegroundColor Cyan

# Create routing file for Tenant App
$routingPath = "$tenantAppPath\app\routes\draft.py"
$routingDir = Split-Path $routingPath

if (-not (Test-Path $routingDir)) {
    New-Item -ItemType Directory -Path $routingDir -Force | Out-Null
}

$routingCode = @"
"""
DRAFT Service - Customer Portal Routing
Serves the DRAFT Customer Portal UI
"""

from fastapi import APIRouter
from fastapi.responses import FileResponse
from pathlib import Path

router = APIRouter()

# Get web directory path
WEB_DIR = Path(__file__).parent.parent.parent / "web" / "draft"

@router.get("/draft")
async def draft_portal():
    """
    Serve DRAFT Customer Portal
    """
    return FileResponse(WEB_DIR / "index.html")

@router.get("/draft/{file_path:path}")
async def draft_static_files(file_path: str):
    """
    Serve static files for DRAFT portal (CSS, JS, etc.)
    """
    file = WEB_DIR / file_path
    if file.exists() and file.is_file():
        return FileResponse(file)
    else:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="File not found")

"@

Set-Content -Path $routingPath -Value $routingCode
Write-Host "[SUCCESS] Created routing file: app/routes/draft.py" -ForegroundColor Green

Write-Host ""
Write-Host "[INFO] Configuration instructions:" -ForegroundColor Cyan
Write-Host "1. Add to main.py or router.py:"
Write-Host "   from app.routes.draft import router as draft_router"
Write-Host "   app.include_router(draft_router, tags=['DRAFT'])"
Write-Host ""
Write-Host "2. Set environment variables:"
Write-Host "   DRAFT_API_URL=https://draft.truevow.law"
Write-Host "   DRAFT_API_KEY=your-api-key-here"
Write-Host ""
Write-Host "[SUCCESS] Tenant App configuration complete!" -ForegroundColor Green
Write-Host "========================================"
