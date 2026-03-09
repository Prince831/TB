# Quick Installation Guide

## The Problem
You're getting:
- `zsh: command not found: pip` - Use `pip3` or `python3 -m pip` instead
- Permission errors - Use `--user` flag or virtual environment
- Network issues - May be temporary DNS/network problems

## Solution 1: Use `--user` Flag (Easiest)

Install packages to your user directory (no admin rights needed):

```bash
cd mt5-trading-bot
python3 -m pip install --user -r requirements.txt
```

## Solution 2: Use the Installation Script

```bash
cd mt5-trading-bot
bash install_dependencies.sh
```

Or make it executable and run:
```bash
chmod +x install_dependencies.sh
./install_dependencies.sh
```

## Solution 3: Use Virtual Environment (Recommended)

This is the best practice and avoids all permission issues:

```bash
cd mt5-trading-bot

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Optional: install backtesting dependencies
pip install -r requirements-backtesting.txt

# Now you can run the bot
python main.py
```

Set API protection key before using bot control endpoints:
```bash
export TRADING_BOT_API_KEY=change-this-to-a-random-secret
```

**Note**: You'll need to activate the virtual environment each time you open a new terminal:
```bash
cd mt5-trading-bot
source venv/bin/activate
```

## Solution 4: Use the Dependency Checker Script

```bash
cd mt5-trading-bot
python3 check_and_install_dependencies.py
```

This script will:
- Check what's installed
- Install missing packages with `--user` flag
- Show you the status

## Common Commands Reference

| What you want | Command |
|---------------|---------|
| Check Python version | `python3 --version` |
| Check pip version | `python3 -m pip --version` |
| Install one package | `python3 -m pip install --user <package>` |
| Install all packages | `python3 -m pip install --user -r requirements.txt` |
| Check installed packages | `python3 -m pip list` |
| Upgrade pip | `python3 -m pip install --user --upgrade pip` |

## Troubleshooting

### "Operation not permitted"
**Solution**: Use `--user` flag:
```bash
python3 -m pip install --user <package>
```

### "Command not found: pip"
**Solution**: Use `python3 -m pip` instead of `pip`:
```bash
python3 -m pip install <package>
```

### Network/DNS errors
**Solution**: 
1. Check your internet connection
2. Try again later (may be temporary)
3. Use a VPN if DNS is blocked
4. Try: `python3 -m pip install --user --trusted-host pypi.org --trusted-host files.pythonhosted.org <package>`

### Import errors after installation
**Solution**: Make sure Python can find user-installed packages:
```bash
# Add to your ~/.zshrc or ~/.bash_profile:
export PATH="$HOME/Library/Python/3.9/bin:$PATH"
```

Or use virtual environment (recommended).

## Next Steps

After installing dependencies:

1. **Configure credentials**:
   ```bash
   python3 setup_credentials.py
   ```

2. **Test the installation**:
   ```bash
   python3 check_and_install_dependencies.py
   ```

3. **Start the bot**:
   ```bash
   python3 main.py
   ```

4. **Start the dashboard**:
   ```bash
   python3 run_dashboard.py
   ```

## Recommended: Virtual Environment

For the cleanest setup, use a virtual environment:

```bash
# Create venv
python3 -m venv venv

# Activate
source venv/bin/activate

# Install
pip install -r requirements.txt

# Run
python main.py
```

The virtual environment keeps your project dependencies isolated and avoids permission issues.
