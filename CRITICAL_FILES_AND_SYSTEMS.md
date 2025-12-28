# Critical Files and Systems - Trading Bot

This document identifies all critical files and systems required for the trading bot to function, whether committed to git or not.

---

## 🔴 CRITICAL FILES (Bot Cannot Run Without These)

### 1. Core Application Files (MUST EXIST - Committed to Git)

**Entry Point:**
- ✅ `mt5-trading-bot/main.py` - **CRITICAL** - Main entry point, cannot run without this

**Core Modules (All Required):**
- ✅ `mt5-trading-bot/src/connection/mt5_connector.py` - **CRITICAL** - MT5 connection (imported by main.py)
- ✅ `mt5-trading-bot/src/data/market_data.py` - **CRITICAL** - Market data fetching (imported by main.py)
- ✅ `mt5-trading-bot/src/rules/risk_manager.py` - **CRITICAL** - Risk management (imported by main.py)
- ✅ `mt5-trading-bot/src/rules/rule_engine.py` - **CRITICAL** - Rule evaluation (imported by main.py)
- ✅ `mt5-trading-bot/src/execution/order_manager.py` - **CRITICAL** - Order execution (imported by main.py)
- ✅ `mt5-trading-bot/src/utils/logger.py` - **CRITICAL** - Logging (imported by main.py)

**Package Initialization Files:**
- ✅ `mt5-trading-bot/src/__init__.py` - Required for Python package
- ✅ `mt5-trading-bot/src/connection/__init__.py` - Required for imports
- ✅ `mt5-trading-bot/src/data/__init__.py` - Required for imports
- ✅ `mt5-trading-bot/src/rules/__init__.py` - Required for imports
- ✅ `mt5-trading-bot/src/execution/__init__.py` - Required for imports
- ✅ `mt5-trading-bot/src/utils/__init__.py` - Required for imports

**Status**: All committed to git ✅

---

### 2. Configuration Files (MUST EXIST - May or May Not Be Committed)

**Required Configuration:**
- ⚠️ `mt5-trading-bot/config/broker_config.json` - **CRITICAL** - Loaded at startup
  - **Status**: Committed but contains placeholders
  - **Must be configured** with actual credentials before use
  - **Alternative**: Can use environment variables instead

- ⚠️ `mt5-trading-bot/config/trading_rules.json` - **CRITICAL** - Loaded at startup
  - **Status**: Committed ✅
  - **Contains**: Risk parameters, trading rules, configuration

**Environment Variables (Alternative to broker_config.json):**
- ⚠️ `.env` file - **OPTIONAL but RECOMMENDED** - Not committed (in .gitignore)
  - **Status**: Not committed (security)
  - **Contains**: MT5_LOGIN, MT5_PASSWORD, MT5_SERVER, etc.
  - **Priority**: Environment variables override config file

**Status**: 
- `trading_rules.json` - Committed ✅
- `broker_config.json` - Committed but needs configuration ⚠️
- `.env` - Not committed (user must create) ⚠️

---

### 3. Dependency Files (MUST EXIST - Committed to Git)

- ✅ `mt5-trading-bot/requirements.txt` - **CRITICAL** - Lists Python dependencies
  - **Status**: Committed ✅
  - **Contains**: MetaTrader5, pandas, numpy, flask

**Status**: Committed to git ✅

---

## 🟡 IMPORTANT FILES (Bot Works But Missing Features)

### 4. Database Files (OPTIONAL - Created at Runtime)

- ⚠️ `mt5-trading-bot/data/trading_bot.db` - **OPTIONAL** - Created automatically
  - **Status**: Not committed (in .gitignore)
  - **Created by**: `src/database/trade_db.py` on first run
  - **Purpose**: Trade history, performance metrics
  - **Impact**: Bot works without it, but no trade history tracking

- ✅ `mt5-trading-bot/src/database/trade_db.py` - **OPTIONAL** - Database module
  - **Status**: Committed ✅
  - **Impact**: Bot works without using it, but no persistence

**Status**: Code committed, database file created at runtime

---

### 5. Log Files (OPTIONAL - Created at Runtime)

- ⚠️ `mt5-trading-bot/logs/trading_bot_YYYYMMDD.log` - **OPTIONAL** - Created automatically
  - **Status**: Not committed (in .gitignore)
  - **Created by**: `src/utils/logger.py` on first run
  - **Purpose**: Application logs
  - **Impact**: Bot works without it, but no log persistence

**Status**: Code committed, log files created at runtime

---

### 6. Utility Files (OPTIONAL - Enhanced Features)

- ✅ `mt5-trading-bot/src/utils/env_config.py` - **OPTIONAL** - Environment variable support
  - **Status**: Committed ✅
  - **Impact**: Bot works without it (falls back to config file)

- ✅ `mt5-trading-bot/src/database/__init__.py` - **OPTIONAL** - Database package
  - **Status**: Committed ✅

**Status**: Committed to git ✅

---

## 🟢 OPTIONAL FILES (Nice-to-Have, Not Required)

### 7. Test Files (OPTIONAL)

- ✅ `mt5-trading-bot/tests/test_risk_manager.py` - **OPTIONAL** - Unit tests
- ✅ `mt5-trading-bot/tests/__init__.py` - **OPTIONAL** - Test package
- ✅ `mt5-trading-bot/test_connection.py` - **OPTIONAL** - Connection testing script

**Status**: Committed ✅ (not required for bot to run)

---

### 8. Strategy Files (OPTIONAL - Not Currently Used)

- ✅ `mt5-trading-bot/src/strategies/base_strategy.py` - **OPTIONAL** - Base strategy class
- ✅ `mt5-trading-bot/src/strategies/example_strategy.py` - **OPTIONAL** - Example strategy
- ✅ `mt5-trading-bot/src/strategies/__init__.py` - **OPTIONAL** - Strategy package

**Status**: Committed ✅ (not currently integrated)

---

### 9. Documentation Files (OPTIONAL)

- ✅ `mt5-trading-bot/README.md` - **OPTIONAL** - Documentation
- ✅ `mt5-trading-bot/QUICK_START.md` - **OPTIONAL** - Quick start guide
- ✅ `mt5-trading-bot/CONNECTION_STATUS.md` - **OPTIONAL** - Connection docs
- ✅ All other `.md` files - **OPTIONAL** - Documentation

**Status**: Committed ✅ (not required for bot to run)

---

## 🔵 EXTERNAL SYSTEMS (MUST BE INSTALLED/RUNNING)

### 10. System Requirements (MUST EXIST - Not in Repository)

**Python Environment:**
- ⚠️ **Python 3.8+** - **CRITICAL** - Must be installed on system
- ⚠️ **pip** - **CRITICAL** - Python package manager

**Python Packages (Must Be Installed):**
- ⚠️ **MetaTrader5** (>=5.0.45) - **CRITICAL** - MT5 Python API
- ⚠️ **pandas** (>=2.0.0) - **CRITICAL** - Data manipulation
- ⚠️ **numpy** (>=1.24.0) - **CRITICAL** - Numerical operations

**Installation Command:**
```bash
pip install -r requirements.txt
```

**Status**: Not in repository, must be installed separately

---

### 11. MetaTrader 5 Terminal (MUST BE INSTALLED/RUNNING)

- ⚠️ **MT5 Terminal Application** - **CRITICAL** - Must be installed on system
  - **Windows**: `C:\Program Files\MetaTrader 5\terminal64.exe`
  - **Mac**: `/Applications/MetaTrader 5.app/Contents/MacOS/terminal64`
  - **Linux**: Varies by installation

- ⚠️ **MT5 Terminal Must Be Running** - **CRITICAL** - Bot connects to running terminal
- ⚠️ **MT5 Account Must Be Logged In** - **CRITICAL** - Or credentials provided in config
- ⚠️ **Automated Trading Enabled** - **CRITICAL** - Must be enabled in MT5 settings

**Status**: External software, not in repository

---

### 12. Network/System Requirements

- ⚠️ **Internet Connection** - **CRITICAL** - For MT5 broker connection
- ⚠️ **File System Write Access** - **CRITICAL** - For logs, database
- ⚠️ **Read/Write Permissions** - **CRITICAL** - For config files, logs

**Status**: System requirements, not files

---

## 📊 Critical Files Summary

### Must Exist (Bot Cannot Start Without):

1. **Core Python Files** (8 files):
   - `main.py`
   - `src/connection/mt5_connector.py`
   - `src/data/market_data.py`
   - `src/rules/risk_manager.py`
   - `src/rules/rule_engine.py`
   - `src/execution/order_manager.py`
   - `src/utils/logger.py`
   - All `__init__.py` files (6 files)

2. **Configuration Files** (2 files - one can be replaced by env vars):
   - `config/trading_rules.json` - **MUST EXIST**
   - `config/broker_config.json` OR environment variables - **MUST EXIST**

3. **Dependencies File**:
   - `requirements.txt` - **MUST EXIST** (for installation)

**Total Critical Files**: ~16 Python files + 2 config files + 1 requirements file

---

### Created at Runtime (Not Committed):

1. **Database File**:
   - `data/trading_bot.db` - Created automatically

2. **Log Files**:
   - `logs/trading_bot_YYYYMMDD.log` - Created automatically

3. **Environment File** (User Created):
   - `.env` - User must create (not committed for security)

---

### External Dependencies (Not in Repository):

1. **Python Packages** (3 critical):
   - MetaTrader5
   - pandas
   - numpy

2. **System Software**:
   - Python 3.8+
   - MetaTrader 5 Terminal
   - Internet connection

---

## 🔍 File Dependency Tree

```
main.py
├── Requires: config/broker_config.json (or env vars)
├── Requires: config/trading_rules.json
├── Imports: connection/mt5_connector.py
│   ├── Requires: MetaTrader5 package
│   ├── Requires: utils/env_config.py (optional)
│   └── Requires: broker_config.json OR env vars
├── Imports: data/market_data.py
│   ├── Requires: pandas package
│   └── Requires: numpy package
├── Imports: rules/risk_manager.py
├── Imports: rules/rule_engine.py
│   └── Requires: pandas package
├── Imports: execution/order_manager.py
│   └── Requires: MetaTrader5 package
└── Imports: utils/logger.py
    └── Creates: logs/ directory and log files
```

---

## ⚠️ Critical Systems Checklist

### Before Running Bot, Verify:

- [ ] Python 3.8+ installed
- [ ] All packages from requirements.txt installed
- [ ] MetaTrader 5 terminal installed
- [ ] MT5 terminal is running
- [ ] MT5 account logged in (or credentials in config/env)
- [ ] Automated trading enabled in MT5
- [ ] `config/trading_rules.json` exists and is valid
- [ ] `config/broker_config.json` exists with credentials OR environment variables set
- [ ] Internet connection available
- [ ] Write permissions for logs/ and data/ directories

---

## 🚨 What Happens If Critical Files Are Missing?

| Missing File | Impact | Error Message |
|--------------|--------|---------------|
| `main.py` | Bot cannot start | N/A (file doesn't exist) |
| `config/trading_rules.json` | Bot crashes on startup | `FileNotFoundError` or `ValueError` |
| `config/broker_config.json` | Bot crashes on startup | `FileNotFoundError` or `ValueError` |
| Any core Python module | Import error | `ModuleNotFoundError` |
| `requirements.txt` | Cannot install dependencies | Manual package installation needed |
| MetaTrader5 package | Import error | `ModuleNotFoundError: No module named 'MetaTrader5'` |
| pandas package | Import error | `ModuleNotFoundError: No module named 'pandas'` |
| MT5 Terminal not running | Connection fails | `MT5 initialization failed` |
| No credentials | Connection fails | `MT5 login failed` |

---

## 📝 Files That Should NOT Be Committed

**Security Reasons:**
- `.env` - Contains actual credentials
- `config/broker_config.json` - Contains credentials (currently committed with placeholders)
- `*.db` - Database files (user-specific data)
- `logs/*.log` - Log files (may contain sensitive info)

**Build Artifacts:**
- `__pycache__/` - Python bytecode
- `*.pyc` - Compiled Python files

**Status**: All properly ignored in `.gitignore` ✅

---

## 🔐 Security-Critical Files

**Files Containing Sensitive Data:**
1. `.env` - **MOST SECURE** - Not committed, contains credentials
2. `config/broker_config.json` - **LESS SECURE** - Committed with placeholders, should use env vars
3. `logs/*.log` - **MAY CONTAIN SENSITIVE INFO** - Not committed
4. `data/trading_bot.db` - **MAY CONTAIN SENSITIVE DATA** - Not committed

**Best Practice**: Use environment variables (`.env` file) instead of `broker_config.json` for credentials.

---

## 📦 Minimal Deployment Package

**To deploy bot to new system, you need:**

1. **All Python source files** (from `src/` directory)
2. **main.py**
3. **requirements.txt**
4. **config/trading_rules.json**
5. **config/broker_config.json** (or set environment variables)
6. **Python 3.8+** installed
7. **MetaTrader 5** installed and running
8. **Dependencies installed**: `pip install -r requirements.txt`

**Files created automatically:**
- `logs/` directory and log files
- `data/` directory and database file

---

## 🎯 Quick Reference

**Critical Files (Must Exist):**
- ✅ `main.py`
- ✅ `src/` directory with all Python modules
- ✅ `config/trading_rules.json`
- ✅ `config/broker_config.json` OR environment variables
- ✅ `requirements.txt`

**Critical Systems (Must Be Installed):**
- ⚠️ Python 3.8+
- ⚠️ MetaTrader5 Python package
- ⚠️ pandas Python package
- ⚠️ numpy Python package
- ⚠️ MetaTrader 5 Terminal (running)

**Optional Files (Enhance Functionality):**
- Database files (created at runtime)
- Log files (created at runtime)
- Test files
- Documentation files

---

**Last Updated**: December 28, 2025
**Total Critical Files**: ~19 files
**Total Critical Systems**: 5 external dependencies

