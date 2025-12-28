# Quick Start Guide

Get your MT5 trading bot up and running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure Broker Connection

Edit `config/broker_config.json`:

```json
{
  "login": YOUR_MT5_LOGIN,
  "password": "YOUR_PASSWORD",
  "server": "YOUR_BROKER-Demo",
  "symbol": "EURUSD",
  "timeframe": "M15",
  "path": "C:\\Program Files\\MetaTrader 5\\terminal64.exe"
}
```

**Important**:
- Use a **demo account** first!
- Find your server name in MT5: Tools → Options → Server
- Update the `path` to your MT5 installation location

## Step 3: Configure Trading Rules

Edit `config/trading_rules.json`:

Start with conservative settings:
```json
{
  "max_risk_per_trade": 0.01,
  "max_daily_loss": 0.03,
  "stop_loss_pips": 50,
  "take_profit_pips": 100
}
```

## Step 4: Start MT5 Terminal

1. Open MetaTrader 5 terminal
2. Login to your account
3. Keep it running

## Step 5: Test Connection

**IMPORTANT: Test your connection first!**

```bash
python test_connection.py
```

This will verify:
- MT5 package is installed
- MT5 terminal connection works
- Your credentials are correct
- Trading is enabled on your account
- Symbol is available and tradeable

**Fix any errors before proceeding!**

## Step 6: Run the Bot

```bash
python main.py
```

## What to Expect

You should see:
```
MT5 Algorithmic Trading Bot Starting...
✓ Connected to MT5 successfully
Account: 12345678
Balance: 10000.00 USD
Trading Symbol: EURUSD
Bot started. Monitoring EURUSD on M15 timeframe
```

## First Trade

The bot will:
1. Monitor market data
2. Calculate indicators
3. Evaluate trading rules
4. Execute trades when signals are detected

Watch the console for:
- Signal detection
- Order execution
- Position updates

## Safety Checklist

Before going live:
- [ ] Tested on demo account
- [ ] Verified risk parameters
- [ ] Checked daily loss limits
- [ ] Reviewed trading rules
- [ ] Monitored for at least 24 hours

## Troubleshooting

**"MT5 initialization failed"**
- Make sure MT5 terminal is running
- Check the path in broker_config.json

**"MT5 login failed"**
- Verify credentials
- Check server name (case-sensitive)

**"Order failed"**
- Ensure trading is enabled on account
- Check if market is open
- Verify sufficient margin

## Next Steps

1. Monitor the bot for a few hours
2. Review logs in `logs/` directory
3. Adjust risk parameters if needed
4. Customize trading rules
5. Add your own strategies

## Need Help?

Check the main README.md for detailed documentation.

