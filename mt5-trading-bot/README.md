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

## Prerequisites

1. **MetaTrader 5 Terminal**: Download and install from [MetaQuotes](https://www.metatrader5.com/)
2. **Python 3.8+**: Ensure Python is installed
3. **MT5 Account**: Demo or live account with your broker
4. **Broker API Access**: Ensure your broker allows automated trading

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure your broker settings** (Choose one method):

   **Option A: Environment Variables (RECOMMENDED - Most Secure)**
   ```bash
   # Run the interactive setup script
   python setup_credentials.py
   
   # Or manually create .env file from template
   cp .env.example .env
   # Edit .env with your actual credentials
   ```
   
   **Option B: Config File**
   - Edit `config/broker_config.json`
   - Add your MT5 account login, password, and server
   - Set your trading symbol and timeframe
   
   **Note**: Environment variables override config file values.

4. **Configure trading rules**:
   - Edit `config/trading_rules.json`
   - Adjust risk parameters (max risk per trade, daily loss limit, etc.)
   - Enable/disable trading rules

## Configuration

### Broker Configuration (`config/broker_config.json`)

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
- `server` must match exactly as shown in MT5 terminal

### Trading Rules Configuration (`config/trading_rules.json`)

```json
{
  "max_risk_per_trade": 0.02,
  "max_daily_loss": 0.05,
  "max_position_size": 0.1,
  "stop_loss_pips": 50,
  "take_profit_pips": 100,
  "max_open_positions": 3,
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

See `DASHBOARD_README.md` for complete documentation.

## Usage

### Verify Connection First

**Before running the bot, test your MT5 connection:**

```bash
python test_connection.py
```

This will:
- ✅ Test MT5 package installation
- ✅ Test MT5 terminal connection
- ✅ Test account login
- ✅ Display account information
- ✅ Test symbol availability
- ✅ Test market data retrieval
- ✅ Verify all components work correctly

**Fix any issues before running the main bot!**

### Start the Bot

```bash
python main.py
```

### Stop the Bot

Press `Ctrl+C` to gracefully stop the bot. It will close connections and save logs.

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

## Project Structure

```
mt5-trading-bot/
├── config/
│   ├── broker_config.json      # Broker credentials & settings
│   └── trading_rules.json      # Trading rules configuration
├── src/
│   ├── connection/
│   │   └── mt5_connector.py     # MT5 connection handler
│   ├── data/
│   │   └── market_data.py      # Market data & indicators
│   ├── rules/
│   │   ├── risk_manager.py     # Risk management
│   │   └── rule_engine.py      # Rule evaluation
│   ├── execution/
│   │   └── order_manager.py    # Order execution
│   ├── strategies/
│   │   ├── base_strategy.py    # Base strategy class
│   │   └── example_strategy.py # Example strategy
│   └── utils/
│       └── logger.py           # Logging utilities
├── logs/                        # Log files (created automatically)
├── main.py                      # Main bot entry point
├── requirements.txt            # Python dependencies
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
8. **Monitoring**: Continuously monitors positions and account status

## Safety Features

- ✅ **Read-only validation**: Validates account settings before trading
- ✅ **Daily loss limit**: Automatically stops if daily loss exceeds limit
- ✅ **Position limits**: Prevents over-trading
- ✅ **Margin checks**: Ensures sufficient margin before trading
- ✅ **Stop loss**: Automatic stop loss on all trades
- ✅ **Take profit**: Automatic take profit targets

## Logging

All trading activities are logged to:
- **Console**: Real-time output
- **Log Files**: `logs/trading_bot_YYYYMMDD.log`

Logs include:
- Connection status
- Signal generation
- Order execution
- Position updates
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

- **"MT5 initialization failed"**: 
  - Ensure MT5 terminal is installed and running
  - Check the `path` in broker_config.json is correct
  - Try running MT5 terminal as administrator

- **"MT5 login failed"**:
  - Verify login credentials are correct
  - Check server name matches exactly (case-sensitive)
  - Ensure account allows automated trading

### Trading Issues

- **"Order failed"**:
  - Check if trading is enabled on account
  - Verify sufficient margin
  - Check if symbol is tradeable
  - Ensure market is open

- **"Insufficient free margin"**:
  - Reduce `max_position_size` in trading_rules.json
  - Close existing positions
  - Increase account balance

## Risk Warning

⚠️ **Trading involves substantial risk of loss. This bot is for educational purposes. Always:**
- Test on demo accounts first
- Start with small position sizes
- Monitor the bot closely
- Understand the risks involved
- Never risk more than you can afford to lose

## License

This project is provided as-is for educational purposes. Use at your own risk.

## Support

For issues or questions:
1. Check the logs in `logs/` directory
2. Review configuration files
3. Ensure MT5 terminal is running
4. Verify broker connection

## Next Steps

1. ✅ Test on demo account
2. ✅ Adjust risk parameters
3. ✅ Customize trading rules
4. ✅ Add your own strategies
5. ✅ Monitor performance
6. ⚠️ Only use on live account after thorough testing

---

**Happy Trading! 📈**

