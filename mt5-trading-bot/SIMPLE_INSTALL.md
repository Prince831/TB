# Simple Installation - Virtual Environment (RECOMMENDED)

> Note: `QUICK_INSTALL.md` is now the canonical installation guide. This file is retained for reference.

## The Problem
You're getting permission errors even with `--user` flag. The solution is to use a **virtual environment**.

## One-Command Setup

Run this in your terminal:

```bash
cd /Users/prosperakuusane/Downloads/Broker-Monitor-main/mt5-trading-bot && bash setup_venv.sh
```

This script will:
1. Create a virtual environment
2. Activate it
3. Install all dependencies
4. Show you how to use it

## Manual Setup (If Script Doesn't Work)

```bash
# 1. Navigate to project
cd /Users/prosperakuusane/Downloads/Broker-Monitor-main/mt5-trading-bot

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate it
source venv/bin/activate

# 4. Upgrade pip
pip install --upgrade pip

# 5. Install all packages
pip install -r requirements.txt
```

## Using the Virtual Environment

**Every time you want to use the bot:**

```bash
cd /Users/prosperakuusane/Downloads/Broker-Monitor-main/mt5-trading-bot
source venv/bin/activate
```

You'll see `(venv)` in your prompt, which means it's active.

Then run:
```bash
python main.py          # Start the bot
# or
python run_dashboard.py # Start the dashboard
```

**When you're done:**
```bash
deactivate
```

## Why Virtual Environment?

✅ No permission issues  
✅ Isolated dependencies  
✅ Clean installation  
✅ Easy to remove (just delete `venv` folder)  
✅ Works on all systems  

## Verify Installation

After setup, verify everything works:

```bash
source venv/bin/activate
python3 check_and_install_dependencies.py
```

Or test imports:
```bash
python3 -c "import pandas, flask, numpy; print('✓ All packages work!')"
```

## Troubleshooting

### "python3 -m venv venv" fails
- Make sure Python 3 is installed: `python3 --version`
- Try: `python3 -m venv --help` to verify venv module is available

### "source venv/bin/activate" doesn't work
- Make sure you're in the project directory
- Check that `venv` folder exists: `ls -la venv`

### Packages still fail to install
- Check internet connection
- Try: `pip install --upgrade pip` first
- Install packages one at a time to identify the problem

## Quick Reference

| Task | Command |
|------|---------|
| Create venv | `python3 -m venv venv` |
| Activate | `source venv/bin/activate` |
| Install packages | `pip install -r requirements.txt` |
| Deactivate | `deactivate` |
| Remove venv | `rm -rf venv` |
