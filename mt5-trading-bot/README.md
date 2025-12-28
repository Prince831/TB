# MT5 Algorithmic Trading Bot

A professional algorithmic trading bot for MetaTrader 5 that connects to your broker, implements trading rules, and executes trades automatically with built-in risk management.

## Features

- ✅ **MT5 Integration**: Direct connection to MetaTrader 5 terminal
- ✅ **Risk Management**: Automatic position sizing, stop loss, and take profit calculation
- ✅ **Rule Engine**: Configurable trading rules (technical indicators, risk limits, time-based)
- ✅ **Multiple Strategies**: Support for various trading strategies
- ✅ **Real-time Monitoring**: Live account and position monitoring
- ✅ **Comprehensive Logging**: Detailed logs for all trading activities
- ✅ **Safety Features**: Daily loss limits, maximum positions, margin checks
- ✅ **Web Dashboard**: Beautiful web interface for monitoring trades, positions, and performance
- ✅ **Database**: SQLite database for trade history and performance tracking
- ✅ **Environment Variables**: Secure credential management via environment variables

## Prerequisites

⚠️ **IMPORTANT: Platform Requirement**
- **Windows Only**: The MetaTrader5 Python package (`MetaTrader5`) is **only available for Windows**
- This bot requires Windows to run (Windows 7/8/10/11)
- On macOS/Linux, you'll need to use:
  - Windows VM (Parallels, VMware, VirtualBox)
  - Remote Windows server/VPS
  - Boot Camp (on Mac)

1. **Windows Operating System**: Required for MetaTrader5 Python package
2. **MetaTrader 5 Terminal**: Download and install from [MetaQuotes](https://www.metatrader5.com/)
3. **Python 3.8+**: Ensure Python is installed on Windows
4. **MT5 Account**: Demo or live account with your broker
5. **Broker API Access**: Ensure your broker allows automated trading

## Quick Start

### 1. Install Dependencies

**⚠️ Windows Required**: These commands must be run on Windows.

```bash
cd mt5-trading-bot
pip install -r requirements.txt
```

**Note**: On macOS/Linux, `MetaTrader5` package is not available. You must use Windows (or Windows VM/server).

### 2. Configure Credentials

**Option A: Environment Variables (RECOMMENDED - Most Secure)**

Run the interactive setup script:
```bash
python setup_credentials.py
```

Or manually create `.env` file:
```bash
cp env.example .env
# Edit .env with your actual credentials
```

Required environment variables:
```bash
MT5_LOGIN=12345678
MT5_PASSWORD=your_password_here
MT5_SERVER=YourBroker-Demo
```

**Option B: Config File**

Edit `config/broker_config.json`:
```json
{
  "login": 12345678,
  "password": "your_password",
  "server": "YourBroker-Demo",
  "symbol": "EURUSD",
  "timeframe": "M15",
  "path": "C:\\Program Files\\MetaTrader 5\\terminal64.exe"
}
```

**Note**: Environment variables override config file values.

### 3. Configure Trading Rules

Edit `config/trading_rules.json`:
```json
{
  "max_risk_per_trade": 0.02,
  "max_daily_loss": 0.05,
  "stop_loss_pips": 50,
  "take_profit_pips": 100,
  "max_open_positions": 3,
  "rules": [...]
}
```

### 4. Test Connection

**IMPORTANT: Test your connection first!**

```bash
python test_connection.py
```

This will verify:
- ✅ MT5 package is installed
- ✅ MT5 terminal connection works
- ✅ Your credentials are correct
- ✅ Trading is enabled on your account
- ✅ Symbol is available and tradeable

**Fix any errors before proceeding!**

### 5. Start the Bot

```bash
python main.py
```

Press `Ctrl+C` to gracefully stop the bot.

## Web Dashboard

The bot includes a web-based dashboard for monitoring trades, positions, and performance.

### Start the Dashboard

```bash
python run_dashboard.py
```

Then open your browser to: **http://localhost:5000**

### Dashboard Features

- 📊 **Real-time Metrics**: Total profit, win rate, profit factor, drawdown
- 📈 **Performance Charts**: Daily performance and profit distribution
- 💼 **Position Management**: Monitor all open positions
- 📝 **Trade History**: View complete trade history
- 🔍 **Bot Status**: Monitor bot and MT5 connection status
- 📱 **Responsive Design**: Works on desktop and mobile

The dashboard updates automatically every 5 seconds and works even if the bot is not currently running.

### API Endpoints

All API endpoints are available at `/api/*`:

- `GET /api/status` - Bot and MT5 connection status
- `GET /api/trades` - Trade history (supports `limit`, `symbol` filters)
- `GET /api/positions` - Current open positions
- `GET /api/performance` - Performance statistics and daily metrics
- `GET /api/config` - Bot configuration (safe, no sensitive data)
- `GET /api/health` - Health check endpoint

## Configuration

### Broker Configuration

**Using Environment Variables (Recommended)**:
```bash
# Required
MT5_LOGIN=12345678
MT5_PASSWORD=your_password_here
MT5_SERVER=YourBroker-Demo

# Optional (has defaults)
MT5_PATH=C:\Program Files\MetaTrader 5\terminal64.exe
MT5_SYMBOL=EURUSD
MT5_TIMEFRAME=M15
MT5_DB_PATH=./data/trading_bot.db
MT5_LOG_LEVEL=INFO
MT5_DEBUG=false
```

**Using Config File** (`config/broker_config.json`):
```json
{
  "login": 12345678,
  "password": "your_password",
  "server": "YourBroker-Demo",
  "symbol": "EURUSD",
  "timeframe": "M15",
  "path": "C:\\Program Files\\MetaTrader 5\\terminal64.exe"
}
```

**Important Notes**:
- Use a **demo account** for testing first
- The `path` should point to your MT5 terminal executable
- `server` must match exactly as shown in MT5 terminal (case-sensitive)
- Find server name in MT5: Tools → Options → Server

### Trading Rules Configuration

Edit `config/trading_rules.json`:

```json
{
  "max_risk_per_trade": 0.02,
  "max_daily_loss": 0.05,
  "max_position_size": 0.1,
  "stop_loss_pips": 50,
  "take_profit_pips": 100,
  "max_open_positions": 3,
  "check_interval_seconds": 60,
  "connection_check_interval_seconds": 30,
  "reconnect_max_attempts": 3,
  "magic_number": 234000,
  "order_deviation_points": 20,
  "trading_hours": {
    "enabled": false,
    "start_hour": 8,
    "end_hour": 18
  },
  "rules": [...]
}
```

**Risk Parameters**:
- `max_risk_per_trade`: Maximum risk per trade as percentage of account (0.02 = 2%)
- `max_daily_loss`: Maximum daily loss before stopping (0.05 = 5%)
- `max_position_size`: Maximum position size as percentage of account (0.1 = 10%)
- `stop_loss_pips`: Default stop loss in pips
- `take_profit_pips`: Default take profit in pips
- `max_open_positions`: Maximum number of open positions

## Trading Rules

The bot supports multiple types of trading rules:

### 1. Technical Analysis Rules

- **MA_Crossover**: Moving average crossover strategy
- **RSI_Oversold_Overbought**: RSI-based entry signals
- **MACD_Crossover**: MACD indicator signals
- **Bollinger_Bands**: Bollinger band breakout strategy

### 2. Risk Management Rules

- **Daily_Loss_Limit**: Automatically stops trading if daily loss limit is reached
- **Max_Positions**: Prevents opening new positions if maximum is reached

### 3. Time-Based Rules

- **Trading Hours**: Restrict trading to specific hours

## Database

The bot uses SQLite database (`data/trading_bot.db`) to store:

- **Trade History**: All executed trades with entry/exit prices, profit, etc.
- **Open Positions**: Current positions being tracked
- **Performance Metrics**: Daily performance statistics (win rate, profit factor, etc.)

The database is automatically created and managed. All trades are logged automatically when executed.

## Project Structure

```
mt5-trading-bot/
├── config/
│   ├── broker_config.json      # Broker credentials & settings
│   └── trading_rules.json      # Trading rules configuration
├── src/
│   ├── api/
│   │   └── app.py              # Web dashboard API server
│   ├── connection/
│   │   └── mt5_connector.py    # MT5 connection handler
│   ├── data/
│   │   └── market_data.py      # Market data & indicators
│   ├── database/
│   │   └── trade_db.py         # Database operations
│   ├── rules/
│   │   ├── risk_manager.py     # Risk management
│   │   └── rule_engine.py      # Rule evaluation
│   ├── execution/
│   │   └── order_manager.py    # Order execution
│   ├── strategies/
│   │   ├── base_strategy.py    # Base strategy class
│   │   └── example_strategy.py # Example strategy
│   └── utils/
│       ├── env_config.py       # Environment variable handling
│       └── logger.py           # Logging utilities
├── static/
│   ├── css/
│   │   └── dashboard.css       # Dashboard styles
│   └── js/
│       └── dashboard.js        # Dashboard JavaScript
├── templates/
│   └── dashboard.html          # Dashboard HTML
├── data/                       # Database directory (created automatically)
├── logs/                       # Log files (created automatically)
├── main.py                     # Main bot entry point
├── run_dashboard.py            # Dashboard server runner
├── setup_credentials.py        # Interactive credential setup
├── test_connection.py          # Connection test script
├── requirements.txt            # Python dependencies
├── env.example                 # Environment variables template
└── README.md                   # This file
```

## How It Works

1. **Connection**: Bot connects to MT5 terminal using your credentials
2. **Data Collection**: Fetches market data (OHLCV) for the configured symbol
3. **Indicator Calculation**: Calculates technical indicators (SMA, RSI, MACD, etc.)
4. **Rule Evaluation**: Evaluates all enabled trading rules
5. **Risk Validation**: Checks if trade meets risk management criteria
6. **Position Sizing**: Calculates optimal position size based on risk
7. **Order Execution**: Places buy/sell orders with stop loss and take profit
8. **Database Logging**: Logs all trades and positions to database
9. **Monitoring**: Continuously monitors positions and account status

## Safety Features

- ✅ **Read-only validation**: Validates account settings before trading
- ✅ **Daily loss limit**: Automatically stops if daily loss exceeds limit
- ✅ **Position limits**: Prevents over-trading
- ✅ **Margin checks**: Ensures sufficient margin before trading
- ✅ **Stop loss**: Automatic stop loss on all trades
- ✅ **Take profit**: Automatic take profit targets
- ✅ **Connection health checks**: Automatic reconnection if connection drops
- ✅ **Config validation**: Validates all configurations before starting

## Logging

All trading activities are logged to:
- **Console**: Real-time output
- **Log Files**: `logs/trading_bot_YYYYMMDD.log` (with rotation, max 10MB per file, 5 backups)

Logs include:
- Connection status
- Signal generation
- Order execution
- Position updates
- Database operations
- Error messages
- Risk summaries

## Example Output

```
2025-01-20 10:30:00 - TradingBot - INFO - MT5 Algorithmic Trading Bot Starting...
2025-01-20 10:30:01 - TradingBot - INFO - ✓ Connected to MT5 successfully
2025-01-20 10:30:01 - TradingBot - INFO - Account: 12345678
2025-01-20 10:30:01 - TradingBot - INFO - Balance: 10000.00 USD
2025-01-20 10:30:02 - TradingBot - INFO - 🟢 BUY SIGNAL DETECTED
2025-01-20 10:30:02 - TradingBot - INFO - Entry Price: 1.08500
2025-01-20 10:30:02 - TradingBot - INFO - Lot Size: 0.10
2025-01-20 10:30:03 - TradingBot - INFO - ✅ Buy order executed successfully
2025-01-20 10:30:03 - TradingBot - DEBUG - Trade logged to database: ticket 12345
```

## Adding Custom Strategies

1. Create a new strategy class inheriting from `BaseStrategy`
2. Implement required methods:
   - `generate_signal()`
   - `calculate_entry_price()`
   - `calculate_stop_loss()`
   - `calculate_take_profit()`
3. Add strategy to rule engine configuration

## Troubleshooting

### Connection Issues

**"MT5 initialization failed"**:
- Ensure MT5 terminal is installed and running
- Check the `path` in broker_config.json or `MT5_PATH` environment variable is correct
- Try running MT5 terminal as administrator

**"MT5 login failed"**:
- Verify login credentials are correct
- Check server name matches exactly (case-sensitive)
- Ensure account allows automated trading
- Verify MT5 terminal is logged in

**"Trading not allowed"**:
- Enable automated trading in MT5: Tools → Options → Expert Advisors
- Check "Allow automated trading" checkbox

### Trading Issues

**"Order failed"**:
- Check if trading is enabled on account
- Verify sufficient margin
- Check if symbol is tradeable
- Ensure market is open

**"Insufficient free margin"**:
- Reduce `max_position_size` in trading_rules.json
- Close existing positions
- Increase account balance

### Dashboard Issues

**Dashboard shows "Disconnected"**:
- Ensure MT5 terminal is running
- Check that broker credentials are configured correctly
- Verify MT5 is logged in

**No data shown**:
- Make sure the bot has executed some trades (database needs data)
- Check that `data/trading_bot.db` exists and has data
- Verify database permissions

**Charts not displaying**:
- Check browser console for JavaScript errors
- Ensure Chart.js is loading (check network tab)
- Verify API endpoints are returning data

## Security Best Practices

1. ✅ **Use `.env` file** (not committed to git) for credentials
2. ✅ **Never commit actual credentials** to git
3. ✅ **Use demo account first** for testing
4. ✅ **Keep credentials private** - don't share
5. ✅ **Use environment variables** for production
6. ✅ **Review `.gitignore`** to ensure sensitive files are excluded

## Risk Warning

⚠️ **Trading involves substantial risk of loss. This bot is for educational purposes. Always:**

- Test on demo accounts first
- Start with small position sizes
- Monitor the bot closely
- Understand the risks involved
- Never risk more than you can afford to lose
- Review and understand all trading rules before use

## License

This project is provided as-is for educational purposes. Use at your own risk.

## Support

For issues or questions:
1. Check the logs in `logs/` directory
2. Review configuration files
3. Ensure MT5 terminal is running
4. Verify broker connection
5. Run `python test_connection.py` to diagnose connection issues

## Next Steps

1. ✅ Test on demo account
2. ✅ Adjust risk parameters
3. ✅ Customize trading rules
4. ✅ Add your own strategies
5. ✅ Monitor performance using dashboard
6. ✅ Review database for trade history
7. ⚠️ Only use on live account after thorough testing

---

**Happy Trading! 📈**
