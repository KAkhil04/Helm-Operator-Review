# Install Required Tools for Vendor Security Review
# Run this script as Administrator

Write-Host "=========================================================================="  -ForegroundColor Cyan
Write-Host "Installing Required Tools for Vendor Product Security Review" -ForegroundColor Cyan
Write-Host "==========================================================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as administrator
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
$isAdmin = $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Right-click PowerShell and select 'Run as Administrator', then run this script again." -ForegroundColor Yellow
    Write-Host ""
    pause
    exit 1
}

Write-Host "✓ Running as Administrator" -ForegroundColor Green
Write-Host ""

# Install kubectl
Write-Host "Installing kubectl..." -ForegroundColor Yellow
choco install kubernetes-cli -y --force
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ kubectl installed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ kubectl installation failed" -ForegroundColor Red
}
Write-Host ""

# Install helm
Write-Host "Installing Helm..." -ForegroundColor Yellow
choco install kubernetes-helm -y --force
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Helm installed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Helm installation failed" -ForegroundColor Red
}
Write-Host ""

# Install yq
Write-Host "Installing yq..." -ForegroundColor Yellow
choco install yq -y --force
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ yq installed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ yq installation failed" -ForegroundColor Red
}
Write-Host ""

# Install jq
Write-Host "Installing jq..." -ForegroundColor Yellow
choco install jq -y --force
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ jq installed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ jq installation failed" -ForegroundColor Red
}
Write-Host ""

Write-Host "=========================================================================="  -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Cyan
Write-Host "==========================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Please close and reopen your terminal for the changes to take effect." -ForegroundColor Yellow
Write-Host ""
Write-Host "Then verify installation by running:" -ForegroundColor Cyan
Write-Host "  kubectl version --client" -ForegroundColor White
Write-Host "  helm version" -ForegroundColor White
Write-Host "  yq --version" -ForegroundColor White
Write-Host "  jq --version" -ForegroundColor White
Write-Host ""
pause
