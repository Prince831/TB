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

## Prerequisites

1. **MetaTrader 5 Terminal**: Download and install from [MetaQuotes](https://www.metatrader5.com/)
2. **Python 3.8+**: Ensure Python is installed
3. **MT5 Account**: Demo or live account with your broker
4. **Broker API Access**: Ensure your broker allows automated trading

## Quick Start

1. **Install Python dependencies**:
```bash
cd mt5-trading-bot
pip install -r requirements.txt
```

2. **Configure your broker settings**:
   - Edit `mt5-trading-bot/config/broker_config.json`
   - Add your MT5 account login, password, and server
   - Set your trading symbol and timeframe

3. **Configure trading rules**:
   - Edit `mt5-trading-bot/config/trading_rules.json`
   - Adjust risk parameters (max risk per trade, daily loss limit, etc.)
   - Enable/disable trading rules

4. **Run the bot**:
```bash
cd mt5-trading-bot
python main.py
```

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
└── README.md                   # Detailed documentation
```

## Documentation

For detailed documentation, see:
- `mt5-trading-bot/README.md` - Complete documentation
- `mt5-trading-bot/QUICK_START.md` - Quick start guide
- `mt5-trading-bot/CONNECTION_STATUS.md` - Connection troubleshooting
- `mt5-trading-bot/RUN_TEST_INSTRUCTIONS.md` - Testing instructions

## License

See the LICENSE file in the mt5-trading-bot directory for details.

