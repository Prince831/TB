# Setting Up Multiple Symbols

Since `broker_config.json` is in `.gitignore` (for security), you need to update it manually on each machine where you run the bot.

## Quick Setup on Windows

1. Navigate to: `mt5-trading-bot/config/broker_config.json`

2. Update the file to include multiple symbols:

```json
{
  "login": YOUR_LOGIN_NUMBER,
  "password": "YOUR_PASSWORD",
  "server": "YOUR_SERVER",
  "path": "C:\\Program Files\\MetaTrader 5\\terminal64.exe",
  "symbols": ["XAUUSD", "BTCUSD"],
  "timeframe": "M15"
}
```

**Important**: Use the `symbols` array (not `symbol`) for multiple symbols.

3. Verify your configuration:

```powershell
python check_symbols.py
```

This will show you which symbols are configured.

4. Restart the bot and dashboard:

- Stop the bot (if running)
- Start the bot: `python main.py`
- Start the dashboard: `python run_dashboard.py`

## What to Expect

Once configured correctly, you should see:

### In Bot Logs:
```
✓ Loaded 2 symbol(s) from config: XAUUSD, BTCUSD
Trading Symbols: XAUUSD, BTCUSD
Bot started. Monitoring XAUUSD, BTCUSD on M15 timeframe

--- Processing XAUUSD ---
...
--- Processing BTCUSD ---
```

### In Dashboard:
- **Symbols Being Monitored** section shows both symbols
- Positions table shows color-coded symbols
- Trades table shows color-coded symbols

## Troubleshooting

### Bot only shows one symbol:
- Check that you're using `"symbols": [...]` (plural) not `"symbol": "..."` (singular)
- Restart the bot after changing config

### Dashboard doesn't show symbols:
- Make sure the dashboard is reading from the same config file
- Restart the dashboard after changing config
- Check browser cache (hard refresh: Ctrl+F5)

### BTCUSD not trading:
- Verify BTCUSD is available in your MT5 broker
- Check that the symbol name matches exactly (case-sensitive)
- Check bot logs for errors like "Failed to get market data for BTCUSD"

