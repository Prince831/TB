# Trading Bot Dashboard

A web-based dashboard for monitoring and managing your MT5 trading bot.

## Features

- 📊 **Real-time Metrics**: View key performance indicators at a glance
- 📈 **Performance Charts**: Visualize daily performance and profit distribution
- 💼 **Position Management**: Monitor all open positions in real-time
- 📝 **Trade History**: View complete trade history with filters
- 🔍 **Bot Status**: Monitor bot and MT5 connection status
- 📱 **Responsive Design**: Works on desktop and mobile devices

## Quick Start

### 1. Install Dependencies

Dependencies are already in `requirements.txt`. Flask and Flask-CORS should already be installed:

```bash
pip install -r requirements.txt
```

### 2. Start the Dashboard

```bash
python run_dashboard.py
```

Or run the API server directly:

```bash
cd src/api
python app.py
```

### 3. Access the Dashboard

Open your browser and navigate to:
```
http://localhost:5000
```

The dashboard will automatically refresh every 5 seconds to show the latest data.

## API Endpoints

All API endpoints are available at `/api/*`:

### GET `/api/status`
Get bot and MT5 connection status.

**Response:**
```json
{
  "bot_running": true,
  "mt5_connected": true,
  "symbol": "EURUSD",
  "timeframe": "M15",
  "account_info": {...},
  "timestamp": "2025-12-28T12:00:00"
}
```

### GET `/api/trades`
Get trade history.

**Query Parameters:**
- `symbol` (optional): Filter by symbol
- `limit` (optional): Maximum number of trades
- `start_date` (optional): Start date (ISO format)
- `end_date` (optional): End date (ISO format)

**Response:**
```json
{
  "trades": [...],
  "count": 10,
  "timestamp": "2025-12-28T12:00:00"
}
```

### GET `/api/positions`
Get current open positions.

**Query Parameters:**
- `symbol` (optional): Filter by symbol

**Response:**
```json
{
  "positions": [...],
  "count": 2,
  "timestamp": "2025-12-28T12:00:00"
}
```

### GET `/api/performance`
Get performance statistics and daily metrics.

**Query Parameters:**
- `symbol` (optional): Filter by symbol
- `days` (optional): Number of days for daily metrics (default: 30)

**Response:**
```json
{
  "statistics": {
    "total_profit": 1000.00,
    "win_rate": 65.5,
    "profit_factor": 1.85,
    ...
  },
  "daily_metrics": [...],
  "timestamp": "2025-12-28T12:00:00"
}
```

### GET `/api/config`
Get bot configuration (safe, no sensitive data).

**Response:**
```json
{
  "max_risk_per_trade": 0.02,
  "max_daily_loss": 0.05,
  "stop_loss_pips": 50,
  "take_profit_pips": 100,
  ...
}
```

### GET `/api/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-28T12:00:00"
}
```

## Dashboard Features

### Key Metrics Cards
- **Total Profit**: Cumulative profit/loss
- **Win Rate**: Percentage of winning trades
- **Total Trades**: Number of completed trades
- **Open Positions**: Current number of open positions
- **Profit Factor**: Ratio of gross profit to gross loss
- **Max Drawdown**: Maximum drawdown percentage

### Charts
- **Daily Performance**: Line chart showing daily profit and balance over time
- **Profit Distribution**: Doughnut chart showing winning vs losing trades

### Current Positions Table
Shows all open positions with:
- Ticket number
- Symbol
- Order type (BUY/SELL)
- Volume
- Entry price
- Current price
- Current profit
- Stop loss and take profit levels
- Entry time

### Trade History Table
Shows recent trades with:
- Ticket number
- Symbol
- Order type
- Volume
- Entry and exit prices
- Profit
- Entry and exit times

### Bot Status
Displays:
- Bot running status
- MT5 connection status
- Trading symbol and timeframe
- Account balance
- Last update timestamp

## Configuration

The dashboard reads data from:
- Database: `data/trading_bot.db` (SQLite)
- Config: `config/trading_rules.json`
- Broker Config: `config/broker_config.json` (for MT5 connection status)

## Notes

- The dashboard updates automatically every 5 seconds
- All data is read-only (dashboard doesn't modify bot configuration)
- The dashboard works even if the bot is not currently running
- MT5 connection status is checked in real-time when viewing the dashboard

## Troubleshooting

**Dashboard shows "Disconnected"**
- Ensure MT5 terminal is running
- Check that broker credentials are configured correctly
- Verify MT5 is logged in

**No data shown**
- Make sure the bot has executed some trades (database needs data)
- Check that `data/trading_bot.db` exists and has data
- Verify database permissions

**Charts not displaying**
- Check browser console for JavaScript errors
- Ensure Chart.js is loading (check network tab)
- Verify API endpoints are returning data

## Development

To modify the dashboard:

- **Frontend**: Edit files in `templates/` and `static/`
- **Backend**: Edit `src/api/app.py`
- **Styles**: Edit `static/css/dashboard.css`
- **JavaScript**: Edit `static/js/dashboard.js`

After making changes, refresh the browser to see updates (or restart the server if backend changes).

## Security Note

The dashboard is designed for local use. If deploying to a network:
- Add authentication
- Use HTTPS
- Restrict access to trusted IPs
- Don't expose sensitive data in API responses

