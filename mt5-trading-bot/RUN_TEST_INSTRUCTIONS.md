# How to Run the MT5 Connection Test

## Issue: Python Not Found

The system cannot find a working Python installation. You need to install Python first.

## Solution: Install Python

### Option 1: Install from python.org (Recommended)

1. **Download Python:**
   - Go to: https://www.python.org/downloads/
   - Download Python 3.8 or higher (3.11 or 3.12 recommended)

2. **Install Python:**
   - Run the installer
   - **IMPORTANT:** Check "Add Python to PATH" during installation
   - Click "Install Now"

3. **Verify Installation:**
   - Open a new PowerShell/Command Prompt window
   - Run: `python --version`
   - Should show: `Python 3.x.x`

4. **Install Required Packages:**
   ```powershell
   pip install -r requirements.txt
   ```

5. **Run the Test:**
   ```powershell
   python test_connection.py
   ```

### Option 2: Use Windows Store Python (Alternative)

1. Open Microsoft Store
2. Search for "Python 3.11" or "Python 3.12"
3. Install it
4. **Disable Windows Store Aliases:**
   - Go to: Settings → Apps → App execution aliases
   - Turn OFF "python.exe" and "python3.exe" aliases
   - This prevents the redirect to Microsoft Store

5. Then use Python from the Store installation

## Quick Test Commands

After installing Python, verify it works:

```powershell
# Check Python version
python --version

# Check if packages are installed
python -c "import MetaTrader5; print('MT5 OK')"
python -c "import pandas; print('pandas OK')"
python -c "import numpy; print('numpy OK')"
```

## Running the Connection Test

Once Python is installed:

1. **Navigate to the project directory:**
   ```powershell
   cd C:\Users\MDC\Downloads\Broker-Monitor-main\mt5-trading-bot
   ```

2. **Update configuration** (if not done already):
   - Edit `config/broker_config.json`
   - Add your MT5 login, password, and server

3. **Start MT5 Terminal:**
   - Open MetaTrader 5
   - Log in to your account
   - Keep it running

4. **Run the test:**
   ```powershell
   python test_connection.py
   ```

## What the Test Will Check

The test script will verify:

1. ✅ MT5 Python package is installed
2. ✅ MT5 terminal can be connected
3. ✅ Login credentials work
4. ✅ Account information can be retrieved
5. ✅ Trading symbol is available
6. ✅ Market data can be fetched
7. ✅ Positions can be retrieved
8. ✅ Connector class works correctly

## Expected Output

When everything works, you should see:

```
============================================================
  MT5 CONNECTION TEST
============================================================
✅ Configuration loaded from config/broker_config.json

============================================================
  Testing MT5 Package Installation
============================================================
✅ MT5 package installed: Version (5, 0, 45, 0)

============================================================
  Testing MT5 Terminal Connection
============================================================
✅ MT5 terminal connected!

... (more test results)

============================================================
  Test Summary
============================================================
Tests passed: 8/8
✅ All tests passed! ✅
✅ Your MT5 connection is working correctly!
```

## Troubleshooting

### "Python was not found"
- Install Python from python.org
- Make sure "Add Python to PATH" was checked during installation
- Restart your terminal after installation

### "MT5 package not installed"
```powershell
pip install MetaTrader5
```

### "MT5 initialization failed"
- Make sure MT5 terminal is running
- Check the path in `broker_config.json` is correct
- Try running as Administrator

### "Login failed"
- Verify credentials in `broker_config.json`
- Check server name matches exactly (case-sensitive)
- Ensure account is active

---

**Next Steps:**
1. Install Python 3.8+ from python.org
2. Install packages: `pip install -r requirements.txt`
3. Update `config/broker_config.json` with your credentials
4. Start MT5 terminal
5. Run: `python test_connection.py`


