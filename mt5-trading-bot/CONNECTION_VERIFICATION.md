# MT5 Connection Verification Guide

This guide will help you verify your MT5 connection step by step.

## Prerequisites Checklist

Before testing the connection, ensure you have:

- [ ] **Python 3.8+** installed
- [ ] **MetaTrader 5 Terminal** installed
- [ ] **MT5 Account** (demo or live)
- [ ] **Python packages** installed (`MetaTrader5`, `pandas`, `numpy`)

## Step 1: Verify Prerequisites

### Option A: Use PowerShell Verification Script

Run the verification script:

```powershell
cd mt5-trading-bot
.\verify_connection.ps1
```

This will check:
- Python installation
- Project structure
- Configuration status
- MT5 terminal path
- Required Python packages

### Option B: Manual Verification

1. **Check Python:**
   ```powershell
   python --version
   ```
   Should show Python 3.8 or higher.

2. **Check Python packages:**
   ```powershell
   pip list | findstr MetaTrader5
   pip list | findstr pandas
   pip list | findstr numpy
   ```

3. **Check MT5 Terminal:**
   - Open MetaTrader 5 terminal
   - Verify it's running and you can log in manually

## Step 2: Configure Broker Settings

Edit `config/broker_config.json` with your actual credentials:

```json
{
  "login": YOUR_ACTUAL_LOGIN,
  "password": "YOUR_ACTUAL_PASSWORD",
  "server": "YOUR_BROKER-Demo",
  "symbol": "EURUSD",
  "timeframe": "M15",
  "path": "C:\\Program Files\\MetaTrader 5\\terminal64.exe"
}
```

**Important:**
- Use a **demo account** for testing
- Server name must match exactly (case-sensitive)
- Find server name in MT5: Tools → Options → Server
- Update the `path` to your actual MT5 installation location

### Finding Your Server Name

1. Open MT5 Terminal
2. Go to: **Tools → Options → Server**
3. Copy the exact server name (case-sensitive)
4. Paste it in `broker_config.json`

### Finding MT5 Installation Path

Common locations:
- `C:\Program Files\MetaTrader 5\terminal64.exe`
- `C:\Program Files (x86)\MetaTrader 5\terminal64.exe`
- Or check: Right-click MT5 shortcut → Properties → Target

## Step 3: Install Dependencies

If packages are missing:

```powershell
pip install -r requirements.txt
```

Or install individually:
```powershell
pip install MetaTrader5
pip install pandas
pip install numpy
```

## Step 4: Test Connection

### Start MT5 Terminal First

**IMPORTANT:** Before running the test script:
1. Open MetaTrader 5 terminal
2. Log in to your account manually
3. Keep the terminal running

### Run Connection Test

```powershell
python test_connection.py
```

## Expected Output

If everything is configured correctly, you should see:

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
ℹ️  Attempting to connect to MT5 at: C:\Program Files\MetaTrader 5\terminal64.exe
✅ MT5 terminal connected!
...

============================================================
  Test Summary
============================================================
Tests passed: 8/8
✅ All tests passed! ✅
✅ Your MT5 connection is working correctly!
```

## Troubleshooting

### Issue: "Python was not found"

**Solution:**
- Install Python from [python.org](https://www.python.org/downloads/)
- Or use Windows Store Python (may have limitations)
- Add Python to PATH during installation

### Issue: "MT5 initialization failed"

**Possible causes:**
1. MT5 terminal not installed
   - Download from [MetaQuotes](https://www.metatrader5.com/)
   
2. MT5 terminal not running
   - Open MT5 terminal manually first
   
3. Incorrect path in config
   - Update `path` in `broker_config.json`
   - Use full path with double backslashes: `C:\\Program Files\\...`

4. Permission issues
   - Try running MT5 terminal as Administrator
   - Try running Python script as Administrator

### Issue: "MT5 login failed"

**Possible causes:**
1. Incorrect credentials
   - Double-check login, password, and server name
   
2. Server name mismatch
   - Server name is case-sensitive
   - Must match exactly as shown in MT5 terminal
   
3. Account locked or suspended
   - Check account status in MT5 terminal
   
4. Automated trading disabled
   - Enable in MT5: Tools → Options → Expert Advisors → Allow automated trading

### Issue: "Trading not allowed on account"

**Solution:**
1. Enable trading in MT5:
   - Tools → Options → Expert Advisors
   - Check "Allow automated trading"
   - Check "Allow DLL imports" (if needed)

2. Verify account settings:
   - Account must allow automated trading
   - Some demo accounts may have restrictions

### Issue: "Symbol not found"

**Solution:**
1. Check symbol name (case-sensitive)
2. Add symbol to Market Watch in MT5
3. Verify symbol is tradeable on your broker

### Issue: "Package not installed"

**Solution:**
```powershell
pip install MetaTrader5 pandas numpy
```

If pip doesn't work:
```powershell
python -m pip install MetaTrader5 pandas numpy
```

## Verification Checklist

Before running the bot:

- [ ] Python 3.8+ installed and accessible
- [ ] All Python packages installed
- [ ] MT5 terminal installed
- [ ] MT5 terminal can be opened and logged in manually
- [ ] `broker_config.json` has correct credentials
- [ ] Server name matches exactly
- [ ] MT5 path is correct
- [ ] Trading enabled in MT5 settings
- [ ] Connection test passes all checks
- [ ] Using demo account for testing

## Next Steps

Once connection is verified:

1. Review `config/trading_rules.json` settings
2. Start with conservative risk parameters
3. Run the bot: `python main.py`
4. Monitor logs in `logs/` directory
5. Test on demo account for at least 24 hours before live trading

## Getting Help

If you encounter issues:

1. Check the logs in `logs/` directory
2. Review error messages carefully
3. Verify all prerequisites are met
4. Ensure MT5 terminal is running
5. Test connection manually in MT5 first

---

**Remember:** Always test on a demo account first!


