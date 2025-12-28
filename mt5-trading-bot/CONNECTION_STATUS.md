# MT5 Connection Status Report

## Current Configuration Status

### Broker Configuration (`config/broker_config.json`)

**Status: ⚠️ Needs Configuration**

Current settings:
- **Login**: `12345678` (placeholder - needs your actual MT5 login)
- **Password**: `your_password_here` (placeholder - needs your actual password)
- **Server**: `YourBroker-Demo` (placeholder - needs your actual broker server)
- **Symbol**: `EURUSD` ✓ (configured)
- **Timeframe**: `M15` ✓ (configured)
- **MT5 Path**: `C:\Program Files\MetaTrader 5\terminal64.exe` (needs verification)

### Action Required

**Before testing the connection, you must:**

1. **Update `config/broker_config.json` with your actual MT5 credentials:**
   ```json
   {
     "login": YOUR_ACTUAL_LOGIN_NUMBER,
     "password": "YOUR_ACTUAL_PASSWORD",
     "server": "YOUR_BROKER-Demo",
     "symbol": "EURUSD",
     "timeframe": "M15",
     "path": "C:\\Program Files\\MetaTrader 5\\terminal64.exe"
   }
   ```

2. **Find your server name:**
   - Open MT5 Terminal
   - Go to: **Tools → Options → Server**
   - Copy the exact server name (case-sensitive!)
   - Example: `ICMarkets-Demo`, `XMGlobal-Demo`, etc.

3. **Verify MT5 installation path:**
   - Check if MT5 is installed at: `C:\Program Files\MetaTrader 5\terminal64.exe`
   - Or: `C:\Program Files (x86)\MetaTrader 5\terminal64.exe`
   - Update the path in config if different

## Prerequisites Checklist

### Python Installation
- [ ] Python 3.8+ installed
- [ ] Python accessible from command line (`python --version` works)
- [ ] If not working, install from [python.org](https://www.python.org/downloads/)

### Python Packages
Install required packages:
```powershell
pip install MetaTrader5
pip install pandas
pip install numpy
```

Or install all at once:
```powershell
pip install -r requirements.txt
```

### MT5 Terminal
- [ ] MetaTrader 5 terminal installed
- [ ] Can open and log in manually
- [ ] Automated trading enabled (Tools → Options → Expert Advisors)

## Testing the Connection

### Step 1: Update Configuration
Edit `config/broker_config.json` with your credentials.

### Step 2: Start MT5 Terminal
**IMPORTANT:** Before running the test:
1. Open MetaTrader 5 terminal
2. Log in to your account manually
3. Keep the terminal running

### Step 3: Run Connection Test
```powershell
python test_connection.py
```

## Expected Test Results

When properly configured, the test should show:

```
✅ MT5 package installed
✅ MT5 terminal connected
✅ Login successful
✅ Account information retrieved
✅ Symbol information retrieved
✅ Market data retrieved
✅ All tests passed: 8/8
```

## Common Issues & Solutions

### Issue: Python not found
**Solution:**
- Install Python from [python.org](https://www.python.org/downloads/)
- Add Python to PATH during installation
- Restart terminal after installation

### Issue: MT5 initialization failed
**Solutions:**
1. Ensure MT5 terminal is running
2. Check the path in config matches your installation
3. Try running as Administrator

### Issue: Login failed
**Solutions:**
1. Verify credentials are correct
2. Check server name matches exactly (case-sensitive)
3. Ensure account is active and not locked

### Issue: Trading not allowed
**Solution:**
- Enable in MT5: Tools → Options → Expert Advisors → Allow automated trading

## Next Steps

1. ✅ Update `config/broker_config.json` with your credentials
2. ✅ Install Python packages: `pip install -r requirements.txt`
3. ✅ Start MT5 terminal and log in
4. ✅ Run: `python test_connection.py`
5. ✅ Fix any errors that appear
6. ✅ Once all tests pass, you can run: `python main.py`

---

**Remember:** Always use a demo account for testing!


