# Install Python dependencies for TrueVow DRAFT Service
# Run from project root: .\scripts\install_requirements.ps1
# Or double-click this file (runs from scripts folder).

$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot -replace "\\scripts$", ""
if (-not (Test-Path "$ProjectRoot\requirements.txt")) {
    $ProjectRoot = Split-Path $PSScriptRoot -Parent
}
if (-not (Test-Path "$ProjectRoot\requirements.txt")) {
    Write-Host "ERROR: requirements.txt not found. Run from project root or scripts folder."
    exit 1
}

Set-Location $ProjectRoot
$venv = Join-Path $ProjectRoot ".venv"
$pip = Join-Path $venv "Scripts\pip.exe"
$activate = Join-Path $venv "Scripts\Activate.ps1"

if (-not (Test-Path $pip)) {
    Write-Host "ERROR: .venv not found. Create it first: python -m venv .venv"
    exit 1
}

Write-Host "Installing from requirements.txt..."
& $pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "`nInstall failed. Fix errors above, then run this script again."
    exit $LASTEXITCODE
}
Write-Host "`nDone. Dependencies installed."
exit 0
