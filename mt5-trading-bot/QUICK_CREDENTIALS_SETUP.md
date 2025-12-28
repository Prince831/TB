# Quick Credentials Setup

## 🚀 Fast Setup (3 Methods)

### Method 1: Interactive Script (EASIEST) ⭐

```bash
cd mt5-trading-bot
python setup_credentials.py
```

Choose option 1 and follow the prompts. The script will create `.env` file automatically.

---

### Method 2: Copy Template (QUICK)

```bash
cd mt5-trading-bot

# Copy the template
cp .env.example .env

# Edit with your credentials
nano .env
# or
code .env
# or
open -a TextEdit .env
```

Then replace the placeholder values:
- `MT5_LOGIN=12345678` → Your actual login number
- `MT5_PASSWORD=your_password_here` → Your actual password
- `MT5_SERVER=YourBroker-Demo` → Your broker server name (exact name from MT5)

---

### Method 3: Edit Config File (LEGACY)

Edit `config/broker_config.json` directly:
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

**⚠️ Note**: Environment variables (Method 1 or 2) override config file values and are more secure.

---

## ✅ Verify Setup

After configuring, test your connection:

```bash
python test_connection.py
```

---

## 🔍 Finding Your MT5 Server Name

1. Open MetaTrader 5 terminal
2. Go to: **Tools → Options → Server**
3. Copy the exact server name (case-sensitive!)

Common examples:
- `ICMarkets-Demo`
- `XMGlobal-Demo`
- `FXTM-Demo`
- `OANDA-Demo`

---

## 📋 What You Need

- **MT5 Login**: Your account number (numeric)
- **MT5 Password**: Your account password
- **MT5 Server**: Exact server name from MT5 terminal
- **MT5 Path**: Usually `C:\Program Files\MetaTrader 5\terminal64.exe` (Windows)

---

## 🎯 Next Steps

1. ✅ Configure credentials (use one of the methods above)
2. ✅ Test connection: `python test_connection.py`
3. ✅ Run bot: `python main.py`

---

**Need more details?** See `CREDENTIALS_SETUP.md` for comprehensive guide.

