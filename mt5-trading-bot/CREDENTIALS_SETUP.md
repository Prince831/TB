# Credentials Setup Guide

This guide will help you configure your MT5 trading bot credentials securely.

## Option 1: Environment Variables (RECOMMENDED - Most Secure)

### Step 1: Create `.env` file

Create a file named `.env` in the `mt5-trading-bot` directory:

```bash
cd mt5-trading-bot
touch .env
```

### Step 2: Add your credentials

Edit the `.env` file and add your MT5 credentials:

```bash
# MT5 Trading Bot Credentials
# DO NOT commit this file to git - it contains sensitive information

# Required: Your MT5 Account Credentials
MT5_LOGIN=12345678
MT5_PASSWORD=your_password_here
MT5_SERVER=YourBroker-Demo

# Optional: MT5 Configuration (has defaults)
MT5_PATH=C:\Program Files\MetaTrader 5\terminal64.exe
MT5_SYMBOL=EURUSD
MT5_TIMEFRAME=M15

# Optional: Database and Logging
MT5_DB_PATH=./data/trading_bot.db
MT5_LOG_LEVEL=INFO
MT5_DEBUG=false
```

### Step 3: Replace placeholders

Replace the following with your actual values:
- `MT5_LOGIN`: Your MT5 account number (numeric)
- `MT5_PASSWORD`: Your MT5 account password
- `MT5_SERVER`: Your broker server name (exact name as shown in MT5 terminal)

### Step 4: Verify `.env` is ignored by git

The `.env` file should be in `.gitignore`. Check:
```bash
grep "\.env" .gitignore
```

**Note**: The bot will automatically read these environment variables when it runs. No additional packages needed for basic environment variable support on Unix/Mac/Windows.

---

## Option 2: Config File (Less Secure)

If you prefer to use the config file instead:

### Step 1: Edit `config/broker_config.json`

```json
{
  "login": 12345678,
  "password": "your_password_here",
  "server": "YourBroker-Demo",
  "path": "C:\\Program Files\\MetaTrader 5\\terminal64.exe",
  "symbol": "EURUSD",
  "timeframe": "M15"
}
```

### Step 2: Replace placeholders

Replace:
- `login`: Your MT5 account number
- `password`: Your MT5 account password  
- `server`: Your broker server name (exact name from MT5 terminal)

**Security Warning**: This file is committed to git (currently has placeholders). For better security, use Option 1 (environment variables) instead.

---

## Priority: Environment Variables Override Config File

If you set environment variables, they will override values in `broker_config.json`. This is the recommended approach for security.

---

## Finding Your MT5 Server Name

1. Open MetaTrader 5 terminal
2. Go to: **Tools → Options → Server**
3. Copy the exact server name (case-sensitive!)
4. Common examples:
   - `ICMarkets-Demo`
   - `XMGlobal-Demo`
   - `FXTM-Demo`
   - `OANDA-Demo`

---

## Finding Your MT5 Installation Path

**Windows:**
- Usually: `C:\Program Files\MetaTrader 5\terminal64.exe`
- Or: `C:\Program Files (x86)\MetaTrader 5\terminal64.exe`

**Mac:**
- Usually: `/Applications/MetaTrader 5.app/Contents/MacOS/terminal64`

**Linux:**
- Varies by installation location

---

## Verification

After setting up credentials, test the connection:

```bash
python test_connection.py
```

This will verify:
- ✅ MT5 package is installed
- ✅ MT5 terminal connection works
- ✅ Your credentials are correct
- ✅ Trading is enabled on your account
- ✅ Symbol is available and tradeable

---

## Security Best Practices

1. ✅ **Use `.env` file** (not committed to git)
2. ✅ **Never commit actual credentials** to git
3. ✅ **Use demo account first** for testing
4. ✅ **Keep credentials private** - don't share
5. ✅ **Use environment variables** for production

---

## Troubleshooting

**"MT5 initialization failed"**
- Check MT5 terminal is running
- Verify MT5_PATH is correct
- Check MT5 terminal is logged in

**"MT5 login failed"**
- Verify login number is correct (numeric)
- Check password is correct
- Verify server name matches exactly (case-sensitive)
- Check internet connection

**"Trading not allowed"**
- Enable automated trading in MT5: Tools → Options → Expert Advisors
- Check "Allow automated trading" checkbox

---

## Quick Start Commands

```bash
# Navigate to bot directory
cd mt5-trading-bot

# Create .env file
cat > .env << 'EOF'
MT5_LOGIN=your_login_here
MT5_PASSWORD=your_password_here
MT5_SERVER=your_server_here
EOF

# Edit with your preferred editor
nano .env
# or
code .env
# or  
open -a TextEdit .env

# Test connection
python test_connection.py

# Run bot
python main.py
```

