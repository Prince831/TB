# Dashboard Quick Start

## Start the Dashboard

```bash
cd mt5-trading-bot
python run_dashboard.py
```

Then open your browser to: **http://localhost:5000**

## What You'll See

The dashboard displays:
- ✅ Real-time bot status and MT5 connection
- ✅ Key performance metrics (profit, win rate, etc.)
- ✅ Performance charts (daily performance, profit distribution)
- ✅ Current open positions
- ✅ Recent trade history
- ✅ Account information

## Requirements

- Python packages already installed (from requirements.txt)
- Database with trade data (will work even if empty)
- MT5 connection (optional, for status check)

## Features

- **Auto-refresh**: Updates every 5 seconds
- **Responsive**: Works on desktop and mobile
- **Real-time**: Shows live data from database
- **Charts**: Visual performance tracking

## Troubleshooting

**"No data" message?**
- This is normal if the bot hasn't executed trades yet
- Run the bot to generate trade data

**Can't connect to MT5?**
- Dashboard still works, just won't show MT5 status
- Make sure MT5 terminal is running and credentials are configured

**Port 5000 already in use?**
- Change port in `run_dashboard.py`: `app.run(..., port=5001)`

