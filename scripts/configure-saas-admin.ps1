# DRAFT Service - SaaS Admin Configuration Script
# Configures API endpoints in SaaS Admin

Write-Host "========================================"
Write-Host "DRAFT Service - SaaS Admin Configuration"
Write-Host "========================================"
Write-Host ""

$draftServicePath = $PSScriptRoot + "\.."
$saasAdminPath = $draftServicePath + "\..\2025-TrueVow-SaaS-Administration"

if (-not (Test-Path $saasAdminPath)) {
    Write-Host "[ERROR] SaaS Admin directory not found: $saasAdminPath" -ForegroundColor Red
    exit 1
}

Write-Host "[INFO] Configuring SaaS Admin API endpoints..." -ForegroundColor Cyan

# Create API configuration file
$configPath = "$saasAdminPath\lib\config\draft-api.ts"
$configDir = Split-Path $configPath

if (-not (Test-Path $configDir)) {
    $null = New-Item -ItemType Directory -Path $configDir -Force
    # Create parent directories if needed
    $parentDir = Split-Path $configDir
    if (-not (Test-Path $parentDir)) {
        $null = New-Item -ItemType Directory -Path $parentDir -Force
    }
}

$configCode = @"
// DRAFT Service - API Configuration for SaaS Admin
export const DRAFT_API_CONFIG = {
    // DRAFT service URL
    apiUrl: process.env.NEXT_PUBLIC_DRAFT_API_URL || 'https://draft.truevow.law',
    
    // Get API key from SaaS Admin auth system
    getApiKey: (): string => {
        // From environment variable
        if (process.env.DRAFT_API_KEY) {
            return process.env.DRAFT_API_KEY;
        }
        
        // From window (if set globally)
        if (typeof window !== 'undefined' && (window as any).DRAFT_API_KEY) {
            return (window as any).DRAFT_API_KEY;
        }
        
        return '';
    },
    
    // API endpoints
    endpoints: {
        compliance: {
            generateReport: '/api/admin/draft/compliance/reports',
            listReports: '/api/admin/draft/compliance/reports',
            getReport: (id: string) => `/api/admin/draft/compliance/reports/${id}`,
            exportReport: (id: string, format: 'pdf' | 'csv' | 'json') => 
                `/api/admin/draft/compliance/reports/${id}/export?format=${format}`
        }
    }
};

"@

Set-Content -Path $configPath -Value $configCode
Write-Host "[SUCCESS] Created API configuration: lib/config/draft-api.ts" -ForegroundColor Green

Write-Host ""
Write-Host "[INFO] Update compliance-reports-page.tsx to use this config:" -ForegroundColor Cyan
Write-Host "1. Import: import { DRAFT_API_CONFIG } from '@/lib/config/draft-api'"
Write-Host "2. Update fetch URLs to use DRAFT_API_CONFIG.apiUrl"
Write-Host "3. Add Authorization header: Bearer {DRAFT_API_CONFIG.getApiKey()}"
Write-Host ""
Write-Host "[INFO] Set environment variables in .env.local:"
Write-Host "   NEXT_PUBLIC_DRAFT_API_URL=https://draft.truevow.law"
Write-Host "   DRAFT_API_KEY=your-api-key-here"
Write-Host ""
Write-Host "[SUCCESS] SaaS Admin configuration complete!" -ForegroundColor Green
Write-Host "========================================"
