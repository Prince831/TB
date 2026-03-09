# Install Dependencies Now

> Note: `QUICK_INSTALL.md` is now the canonical installation guide. This file is retained for reference.

## Quick Command (Copy & Paste This)

Run this command in your terminal:

```bash
cd /Users/prosperakuusane/Downloads/Broker-Monitor-main/mt5-trading-bot && python3 -m pip install --user pandas numpy flask flask-cors flask-limiter newsapi-python alpha_vantage nltk requests beautifulsoup4 vaderSentiment twilio feedparser python-dotenv
```

## Or Install One at a Time

If the above fails, try installing packages one at a time to see which one fails:

```bash
cd /Users/prosperakuusane/Downloads/Broker-Monitor-main/mt5-trading-bot

python3 -m pip install --user pandas
python3 -m pip install --user numpy
python3 -m pip install --user flask
python3 -m pip install --user flask-cors
python3 -m pip install --user flask-limiter
python3 -m pip install --user newsapi-python
python3 -m pip install --user alpha_vantage
python3 -m pip install --user nltk
python3 -m pip install --user requests
python3 -m pip install --user beautifulsoup4
python3 -m pip install --user vaderSentiment
python3 -m pip install --user twilio
python3 -m pip install --user feedparser
python3 -m pip install --user python-dotenv
```

## Check What Happened

After running, check if packages were installed:

```bash
python3 -m pip list | grep -E "pandas|flask|numpy|requests"
```

## If You Get Network Errors

If you see DNS or network errors, try:

1. **Check your internet connection**
2. **Wait a few minutes and try again** (may be temporary)
3. **Use a different network** (mobile hotspot, etc.)
4. **Try with trusted hosts**:
   ```bash
   python3 -m pip install --user --trusted-host pypi.org --trusted-host files.pythonhosted.org pandas
   ```

## Best Solution: Virtual Environment

If nothing works, use a virtual environment (recommended):

```bash
cd /Users/prosperakuusane/Downloads/Broker-Monitor-main/mt5-trading-bot

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Now install (no --user needed in venv)
pip install pandas numpy flask flask-cors flask-limiter newsapi-python alpha_vantage nltk requests beautifulsoup4 vaderSentiment twilio feedparser python-dotenv

# Or install from requirements.txt
pip install -r requirements.txt
```

## Verify Installation

After installing, verify:

```bash
python3 check_and_install_dependencies.py
```

Or test imports:

```bash
python3 -c "import pandas; import flask; import numpy; print('✓ Core packages work!')"
```
