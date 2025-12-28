# MT5 Connection Verification Script
# PowerShell script to verify prerequisites and test MT5 connection

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  MT5 Connection Verification" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "1. Checking Python installation..." -ForegroundColor Yellow
$pythonPath = Get-Command python -ErrorAction SilentlyContinue
if ($pythonPath) {
    $pythonVersion = python --version 2>&1
    Write-Host "   ✓ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "   ✗ Python not found in PATH" -ForegroundColor Red
    Write-Host "   Please install Python 3.8+ from python.org" -ForegroundColor Yellow
    exit 1
}

# Check if we're in the right directory
Write-Host "`n2. Checking project structure..." -ForegroundColor Yellow
if (Test-Path "test_connection.py") {
    Write-Host "   ✓ test_connection.py found" -ForegroundColor Green
} else {
    Write-Host "   ✗ test_connection.py not found" -ForegroundColor Red
    Write-Host "   Please run this script from the mt5-trading-bot directory" -ForegroundColor Yellow
    exit 1
}

if (Test-Path "config\broker_config.json") {
    Write-Host "   ✓ broker_config.json found" -ForegroundColor Green
} else {
    Write-Host "   ✗ broker_config.json not found" -ForegroundColor Red
    exit 1
}

# Check configuration
Write-Host "`n3. Checking configuration..." -ForegroundColor Yellow
$config = Get-Content "config\broker_config.json" | ConvertFrom-Json

if ($config.login -eq 12345678) {
    Write-Host "   ⚠ Configuration has placeholder values" -ForegroundColor Yellow
    Write-Host "   Please update config\broker_config.json with your MT5 credentials" -ForegroundColor Yellow
} else {
    Write-Host "   ✓ Login configured: $($config.login)" -ForegroundColor Green
}

if ($config.password -eq "your_password_here") {
    Write-Host "   ⚠ Password not configured" -ForegroundColor Yellow
} else {
    Write-Host "   ✓ Password configured" -ForegroundColor Green
}

if ($config.server -eq "YourBroker-Demo") {
    Write-Host "   ⚠ Server not configured" -ForegroundColor Yellow
} else {
    Write-Host "   ✓ Server configured: $($config.server)" -ForegroundColor Green
}

# Check MT5 terminal path
Write-Host "`n4. Checking MT5 terminal path..." -ForegroundColor Yellow
$mt5Path = $config.path
if (Test-Path $mt5Path) {
    Write-Host "   ✓ MT5 terminal found at: $mt5Path" -ForegroundColor Green
} else {
    Write-Host "   ✗ MT5 terminal not found at: $mt5Path" -ForegroundColor Red
    Write-Host "   Please update the path in config\broker_config.json" -ForegroundColor Yellow
    Write-Host "   Common locations:" -ForegroundColor Yellow
    Write-Host "     - C:\Program Files\MetaTrader 5\terminal64.exe" -ForegroundColor Gray
    Write-Host "     - C:\Program Files (x86)\MetaTrader 5\terminal64.exe" -ForegroundColor Gray
}

# Check Python packages
Write-Host "`n5. Checking Python packages..." -ForegroundColor Yellow

$mt5Check = python -c "import MetaTrader5; print('OK')" 2>&1
if ($LASTEXITCODE -eq 0 -and $mt5Check -eq "OK") {
    Write-Host "   ✓ MetaTrader5 package installed" -ForegroundColor Green
    $mt5Version = python -c "import MetaTrader5 as mt5; print(mt5.version())" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "     Version: $mt5Version" -ForegroundColor Gray
    }
} else {
    Write-Host "   ✗ MetaTrader5 package not installed" -ForegroundColor Red
    Write-Host "   Run: pip install MetaTrader5" -ForegroundColor Yellow
}

$pandasCheck = python -c "import pandas; print('OK')" 2>&1
if ($LASTEXITCODE -eq 0 -and $pandasCheck -eq "OK") {
    Write-Host "   ✓ pandas package installed" -ForegroundColor Green
} else {
    Write-Host "   ✗ pandas package not installed" -ForegroundColor Red
    Write-Host "   Run: pip install pandas" -ForegroundColor Yellow
}

$numpyCheck = python -c "import numpy; print('OK')" 2>&1
if ($LASTEXITCODE -eq 0 -and $numpyCheck -eq "OK") {
    Write-Host "   ✓ numpy package installed" -ForegroundColor Green
} else {
    Write-Host "   ✗ numpy package not installed" -ForegroundColor Red
    Write-Host "   Run: pip install numpy" -ForegroundColor Yellow
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  Verification Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Update config\broker_config.json with your MT5 credentials" -ForegroundColor White
Write-Host "2. Ensure MT5 terminal is installed and running" -ForegroundColor White
Write-Host "3. Install missing packages: pip install -r requirements.txt" -ForegroundColor White
Write-Host "4. Run the connection test: python test_connection.py" -ForegroundColor White
Write-Host ""

