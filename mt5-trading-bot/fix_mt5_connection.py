#!/usr/bin/env python3
"""
MT5 Connection Fix Script
Diagnoses and fixes MT5 initialization issues
"""
import os
import sys
import subprocess
import platform
from pathlib import Path

def check_mt5_installation():
    """Check if MT5 is properly installed"""
    print("[CHECK] Checking MT5 Installation...")

    mt5_paths = [
        r"C:\Program Files\MetaTrader 5\terminal64.exe",
        r"C:\Program Files (x86)\MetaTrader 5\terminal64.exe",
        r"C:\MetaTrader 5\terminal64.exe"
    ]

    for path in mt5_paths:
        if os.path.exists(path):
            print(f"[SUCCESS] Found MT5 at: {path}")
            return path

    print("[ERROR] MT5 terminal not found in standard locations")
    return None

def check_mt5_running():
    """Check if MT5 is currently running"""
    print("\n[CHECK] Checking if MT5 is running...")

    try:
        result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq terminal64.exe'],
                              capture_output=True, text=True)
        if 'terminal64.exe' in result.stdout:
            print("[SUCCESS] MT5 terminal is running")
            return True
        else:
            print("[ERROR] MT5 terminal is not running")
            return False
    except:
        print("[WARNING] Could not check running processes")
        return False

def check_admin_rights():
    """Check if script is running with admin rights"""
    print("\n[CHECK] Checking administrator rights...")

    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        if is_admin:
            print("[SUCCESS] Running with administrator privileges")
            return True
        else:
            print("[ERROR] Not running with administrator privileges")
            print("   [SOLUTION] Run this script as Administrator")
            return False
    except:
        print("[WARNING] Could not check admin rights")
        return False

def test_mt5_basic():
    """Test basic MT5 initialization"""
    print("\n[CHECK] Testing basic MT5 initialization...")

    try:
        import MetaTrader5 as mt5

        # Try initialization without path
        print("Testing auto-detection...")
        if mt5.initialize():
            print("[SUCCESS] MT5 initialized successfully (auto-detect)")
            mt5.shutdown()
            return True

        # Try with explicit path
        mt5_path = check_mt5_installation()
        if mt5_path:
            print(f"Testing explicit path: {mt5_path}")
            if mt5.initialize(path=mt5_path):
                print("[SUCCESS] MT5 initialized successfully (explicit path)")
                mt5.shutdown()
                return True

        print(f"[ERROR] MT5 initialization failed: {mt5.last_error()}")
        return False

    except ImportError:
        print("[ERROR] MetaTrader5 Python package not installed")
        print("   Run: pip install MetaTrader5")
        return False
    except Exception as e:
        print(f"[ERROR] Exception during MT5 test: {e}")
        return False

def generate_fix_script():
    """Generate a PowerShell script to fix MT5 issues"""
    script_content = '''
# MT5 Connection Fix Script
Write-Host "🔧 MT5 Connection Fix Script" -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Green

# Check if running as administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "❌ Please run this script as Administrator" -ForegroundColor Red
    Write-Host "Right-click the script and select 'Run as administrator'" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit
}

Write-Host "✅ Running with administrator privileges" -ForegroundColor Green

# Find MT5 installation
$mt5Paths = @(
    "C:\\Program Files\\MetaTrader 5\\terminal64.exe",
    "C:\\Program Files (x86)\\MetaTrader 5\\terminal64.exe",
    "C:\\MetaTrader 5\\terminal64.exe"
)

$mt5Path = $null
foreach ($path in $mt5Paths) {
    if (Test-Path $path) {
        $mt5Path = $path
        Write-Host "✅ Found MT5 at: $path" -ForegroundColor Green
        break
    }
}

if (-not $mt5Path) {
    Write-Host "❌ MT5 terminal not found" -ForegroundColor Red
    Write-Host "Please install MetaTrader 5 first" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit
}

# Kill any existing MT5 processes
Write-Host "🔄 Stopping existing MT5 processes..." -ForegroundColor Yellow
Stop-Process -Name "terminal64" -Force -ErrorAction SilentlyContinue

# Start MT5 as administrator
Write-Host "🚀 Starting MT5 as administrator..." -ForegroundColor Green
Write-Host "⚠️  IMPORTANT: In MT5, go to Tools → Options → Expert Advisors tab" -ForegroundColor Red
Write-Host "   ✅ Check 'Allow automated trading'" -ForegroundColor Green
Write-Host "   ✅ Check 'Allow DLL imports'" -ForegroundColor Green
Write-Host "   ✅ Check 'Allow external experts to import functions'" -ForegroundColor Green
Write-Host "   Then click OK and restart MT5" -ForegroundColor Green
Write-Host "" -ForegroundColor White

Start-Process $mt5Path -Verb RunAs

Write-Host "⏳ Waiting for MT5 to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

Write-Host "✅ MT5 started successfully!" -ForegroundColor Green
Write-Host "🔄 Now configure automated trading in MT5 settings" -ForegroundColor Cyan
Write-Host "🧪 Then test the connection with: py test_mt5_connection.py" -ForegroundColor Cyan

Read-Host "Press Enter to continue"
'''

    with open('fix_mt5_connection.ps1', 'w') as f:
        f.write(script_content)

    print("📄 Generated fix script: fix_mt5_connection.ps1")
    print("   Run it with: powershell -ExecutionPolicy Bypass -File fix_mt5_connection.ps1")

def main():
    print("[TOOL] MT5 Connection Diagnostic & Fix Tool")
    print("=" * 50)

    # Run diagnostics
    mt5_path = check_mt5_installation()
    is_running = check_mt5_running()
    is_admin = check_admin_rights()
    basic_test = test_mt5_basic()

    print("\n" + "=" * 50)
    print("[SUMMARY] DIAGNOSTIC SUMMARY")
    print("=" * 50)

    issues = []
    solutions = []

    if not mt5_path:
        issues.append("MT5 not installed")
        solutions.append("Install MetaTrader 5 from https://www.metatrader5.com")

    if not is_running:
        issues.append("MT5 not running")
        solutions.append("Start MT5 terminal")

    if not is_admin:
        issues.append("Not running as administrator")
        solutions.append("Run Python/script as Administrator")

    if not basic_test:
        issues.append("MT5 initialization failed")
        solutions.append("Enable automated trading in MT5 settings")

    if issues:
        print("[ERROR] ISSUES FOUND:")
        for i, issue in enumerate(issues, 1):
            print(f"   {i}. {issue}")

        print("\n[SOLUTION] SOLUTIONS:")
        for i, solution in enumerate(solutions, 1):
            print(f"   {i}. {solution}")

        print("\n[TOOL] GENERATING FIX SCRIPT...")
        generate_fix_script()

    else:
        print("[SUCCESS] All checks passed!")
        print("[SUCCESS] MT5 should be working correctly")

    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()