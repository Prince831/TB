# Dependency Installation Guide

> Note: `QUICK_INSTALL.md` is now the canonical installation guide. This file is retained for reference.

## Quick Start

### Option 1: Automatic Installation (Recommended)
```bash
cd mt5-trading-bot
python3 check_and_install_dependencies.py
```

This script will:
- Check which packages are already installed
- Install any missing required packages
- Show you the status of all dependencies

### Option 2: Manual Installation
```bash
cd mt5-trading-bot
pip install -r requirements.txt
```

## Required Dependencies

All packages listed in `requirements.txt`:

1. **Core Trading**
   - `MetaTrader5>=5.0.45` - ⚠️ **Windows only** (optional on macOS/Linux - bot runs in demo mode)

2. **Data Processing**
   - `pandas>=2.0.0` - Data manipulation and analysis
   - `numpy>=1.24.0` - Numerical computing

3. **Web Dashboard**
   - `flask>=3.0.0` - Web framework
   - `flask-cors>=4.0.0` - CORS support (optional)
   - `flask-limiter>=3.5.0` - Rate limiting (optional)

4. **Market Data & News**
   - `newsapi-python>=0.2.7` - News API client
   - `alpha_vantage>=2.3.1` - Alpha Vantage API
   - `requests>=2.31.0` - HTTP requests
   - `beautifulsoup4>=4.12.0` - Web scraping
   - `feedparser>=6.0.0` - RSS feed parsing

5. **Sentiment Analysis**
   - `nltk>=3.8` - Natural language processing
   - `vaderSentiment>=3.3.2` - Sentiment analysis

6. **Notifications**
   - `twilio>=8.0.0` - SMS notifications (optional)

7. **Configuration**
   - `python-dotenv>=1.0.0` - Environment variable management

## Platform-Specific Notes

### macOS
- Most packages install normally
- `MetaTrader5` will fail (Windows only) - this is expected
- Bot can run in demo mode without MT5

### Windows
- All packages including `MetaTrader5` should install successfully
- Full functionality available

### Linux
- Similar to macOS
- `MetaTrader5` not available
- Bot can run in demo mode

## Verification

After installation, verify packages are installed:

```bash
python3 -m pip list | grep -E "pandas|flask|numpy|MetaTrader"
```

Or run the checker script:
```bash
python3 check_and_install_dependencies.py
```

## Troubleshooting

### Issue: "xcode-select: error: No developer tools were found"
**Solution**: Install Xcode command line tools:
```bash
xcode-select --install
```

### Issue: "Permission denied" when installing
**Solution**: Use `--user` flag:
```bash
pip install --user -r requirements.txt
```

### Issue: MetaTrader5 installation fails (macOS/Linux)
**Status**: This is expected - MetaTrader5 is Windows-only
**Workaround**: Bot will run in demo mode without MT5

### Issue: Package conflicts
**Solution**: Use a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
```

## Virtual Environment (Recommended)

Using a virtual environment is recommended to avoid conflicts:

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run the bot
python main.py
```

## Minimum Required Packages

For basic functionality (without optional features):

**Essential:**
- `pandas`
- `numpy`
- `flask`
- `python-dotenv`
- `requests`

**Optional but Recommended:**
- `flask-cors` (for CORS support)
- `flask-limiter` (for rate limiting)
- `beautifulsoup4` (for web scraping)
- `nltk` (for sentiment analysis)

**Platform-Specific:**
- `MetaTrader5` (Windows only, required for live trading)

## Next Steps

After installing dependencies:

1. **Configure credentials**:
   ```bash
   python setup_credentials.py
   ```
   Or create `.env` file from `env.example`

2. **Test connection** (Windows only):
   ```bash
   python test_mt5_connection.py
   ```

3. **Start the bot**:
   ```bash
   python main.py
   ```

4. **Start the dashboard**:
   ```bash
   python run_dashboard.py
   ```

## Support

If you encounter issues:
1. Check the error message
2. Verify Python version: `python3 --version` (should be 3.8+)
3. Try installing packages one by one to identify the problematic package
4. Check platform compatibility (especially for MetaTrader5)
