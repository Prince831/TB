# Windows Deployment Checklist for MT5 Trading Bot

## 📋 Complete Setup Guide for Windows Environment

### 1. Hardware/Software Prerequisites
- [ ] **Windows OS**: Windows 7/8/10/11 (64-bit required)
- [ ] **RAM**: Minimum 8GB, Recommended 16GB+
- [ ] **Storage**: 50GB+ free space for MT5 data
- [ ] **Internet**: Stable broadband connection
- [ ] **Antivirus**: Configure exceptions for MT5 and Python
- [ ] **Windows Firewall**: Allow MT5 and Python network access

### 2. MetaTrader 5 Installation & Setup
- [ ] **Download MT5**: Install from [MetaQuotes website](https://www.metatrader5.com/)
- [ ] **Create Demo Account**: Use MetaQuotes-Demo server
- [ ] **Enable Automated Trading**: In MT5 → Tools → Options → Expert Advisors → "Allow automated trading"
- [ ] **Disable One-Click Trading**: For safety during initial testing
- [ ] **Install XAUUSD Symbol**: Ensure Gold (XAUUSD) is available in Market Watch
- [ ] **Test Manual Trading**: Place a small demo trade manually to verify account works

### 3. Python Environment Setup
- [ ] **Install Python 3.8+**: Download from [python.org](https://python.org)
- [ ] **Add to PATH**: Enable during installation
- [ ] **Verify Installation**: `python --version` should show 3.8+
- [ ] **Create Virtual Environment**: `python -m venv mt5-trading-bot-env`
- [ ] **Activate Environment**: `mt5-trading-bot-env\Scripts\activate`
- [ ] **Upgrade pip**: `python -m pip install --upgrade pip`

### 4. Dependencies Installation
- [ ] **Navigate to Project**: `cd mt5-trading-bot`
- [ ] **Install Requirements**: `pip install -r requirements.txt`
- [ ] **Verify MetaTrader5**: `python -c "import MetaTrader5; print('MT5 OK')"`
- [ ] **Test News APIs**: `python -c "import requests; print('Requests OK')"`
- [ ] **Check Database**: `python -c "import sqlite3; print('SQLite OK')"`

### 5. Configuration & API Keys
- [ ] **Update broker_config.json**:
  ```json
  {
    "login": "YOUR_MT5_LOGIN",
    "password": "YOUR_MT5_PASSWORD",
    "server": "MetaQuotes-Demo",
    "path": "C:\\Program Files\\MetaTrader 5\\terminal64.exe",
    "symbol": "XAUUSD"
  }
  ```
- [ ] **Verify API Keys**:
  - [ ] NewsAPI key: Already configured
  - [ ] Alpha Vantage key: Already configured
- [ ] **Update .env file** with actual MT5 credentials
- [ ] **Test Configuration**: Run `python test_mt5_connection.py`

### 6. Database Setup
- [ ] **SQLite Database**: Auto-created on first run
- [ ] **Verify Database Creation**: Check for `trades.db` file after first run
- [ ] **Backup Location**: Ensure write permissions in project directory

### 7. Security & Permissions
- [ ] **MT5 Permissions**: Run MT5 as Administrator initially
- [ ] **Python Permissions**: Allow firewall access for API calls
- [ ] **File Permissions**: Ensure project directory has read/write access
- [ ] **API Key Security**: Store keys securely, never commit to version control
- [ ] **Network Security**: Use VPN if required by broker

### 8. Testing & Validation
- [ ] **MT5 Connection Test**: `python test_mt5_connection.py`
- [ ] **Symbol Availability**: `python check_symbols.py`
- [ ] **News API Test**: `python -c "from src.rules.sentiment_analyzer import SentimentAnalyzer; sa = SentimentAnalyzer(); print('News OK')"`
- [ ] **Dashboard Test**: `python run_dashboard.py` (should start web server)
- [ ] **Bot Dry Run**: Test with paper money, no real trades
- [ ] **Risk Management**: Verify stop-loss and position sizing work

### 9. Monitoring & Logging
- [ ] **Log Directory**: Ensure `logs/` directory exists and is writable
- [ ] **Dashboard Access**: Verify web interface loads at http://localhost:5000
- [ ] **Performance Monitoring**: Check system resource usage
- [ ] **Error Handling**: Test bot behavior with network interruptions
- [ ] **Alert System**: Configure email/SMS notifications if needed

### 10. Backup & Recovery
- [ ] **Code Backup**: Keep project files in version control
- [ ] **Database Backup**: Regular backups of `trades.db`
- [ ] **Configuration Backup**: Secure backup of API keys and settings
- [ ] **MT5 Backup**: Backup MT5 installation and settings
- [ ] **Recovery Plan**: Document steps to restore from backup

## 🚀 Startup Sequence

1. **Start MT5 Terminal**: Ensure MT5 is running and logged in
2. **Activate Python Environment**: `mt5-trading-bot-env\Scripts\activate`
3. **Navigate to Project**: `cd mt5-trading-bot`
4. **Start Dashboard**: `python run_dashboard.py` (in separate terminal)
5. **Start Bot**: `python main.py` (in separate terminal)
6. **Monitor**: Check dashboard at http://localhost:5000

## ⚠️ Critical Safety Checks

- [ ] **Demo Account Only**: Never use real money initially
- [ ] **Small Position Sizes**: Start with micro lots (0.01)
- [ ] **Stop Loss Always**: Ensure all trades have stop losses
- [ ] **Monitor Closely**: Never leave bot unattended initially
- [ ] **Emergency Stop**: Know how to manually stop bot and close positions

## 🔧 Troubleshooting

**MT5 Connection Issues:**
- Verify MT5 is running
- Check login credentials
- Ensure server is "MetaQuotes-Demo"
- Try running MT5 as Administrator

**Python Import Errors:**
- Reinstall requirements: `pip install -r requirements.txt`
- Check Python version compatibility
- Verify virtual environment is activated

**API Connection Issues:**
- Check internet connection
- Verify API keys are correct
- Check firewall settings
- Test with simple API call

**Database Issues:**
- Ensure write permissions
- Check disk space
- Verify SQLite installation

## 📞 Support Resources

- **MT5 Documentation**: https://www.metatrader5.com/en/terminal/help
- **Python Documentation**: https://docs.python.org/3/
- **NewsAPI Documentation**: https://newsapi.org/docs
- **Alpha Vantage Documentation**: https://www.alphavantage.co/documentation/

---

**Last Updated**: January 21, 2026
**Status**: Ready for Windows deployment</content>
</xai:function_call">The file WINDOWS_DEPLOYMENT_CHECKLIST.md has been created successfully.