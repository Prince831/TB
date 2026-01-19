"""
Environment Configuration Utilities
Handles loading configuration from environment variables with fallback to config files
"""
import os
from pathlib import Path
from typing import Optional, Dict, Any
import json

# Load .env file if it exists
try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, use system environment variables only


def load_broker_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """Load broker configuration from environment variables or config file
    
    Priority:
    1. Environment variables (most secure)
    2. Config file (for non-sensitive settings)
    
    Environment variables:
    - MT5_LOGIN: MT5 account login number
    - MT5_PASSWORD: MT5 account password
    - MT5_SERVER: MT5 broker server name
    - MT5_PATH: Path to MT5 terminal executable
    - MT5_SYMBOL: Trading symbol (default: XAUUSD)
    - MT5_TIMEFRAME: Trading timeframe (default: M15)
    """
    config: Dict[str, Any] = {}
    
    # Load from config file if path provided
    if config_path:
        config_path_obj = Path(config_path)
        if config_path_obj.exists():
            try:
                with open(config_path_obj, 'r') as f:
                    config = json.load(f)
            except (json.JSONDecodeError, IOError):
                pass  # Config file loading failed, continue with env vars
    
    # Override with environment variables (higher priority)
    # Login (can be int or string)
    login_env = os.getenv('MT5_LOGIN')
    if login_env:
        try:
            config['login'] = int(login_env)
        except ValueError:
            config['login'] = login_env
    
    # Password (always from env if available - most secure)
    password_env = os.getenv('MT5_PASSWORD')
    if password_env:
        config['password'] = password_env
    
    # Server
    server_env = os.getenv('MT5_SERVER')
    if server_env:
        config['server'] = server_env
    
    # MT5 Path
    path_env = os.getenv('MT5_PATH')
    if path_env:
        config['path'] = path_env
    
    # Symbol (with default)
    symbol_env = os.getenv('MT5_SYMBOL')
    if symbol_env:
        config['symbol'] = symbol_env
    elif 'symbol' not in config:
        config['symbol'] = 'XAUUSD'
    
    # Timeframe (with default)
    timeframe_env = os.getenv('MT5_TIMEFRAME')
    if timeframe_env:
        config['timeframe'] = timeframe_env
    elif 'timeframe' not in config:
        config['timeframe'] = 'M15'
    
    return config


def get_database_path() -> Path:
    """Get database path from environment or use default"""
    db_path_env = os.getenv('MT5_DB_PATH')
    if db_path_env:
        return Path(db_path_env)
    else:
        # Default: data directory in project root
        base_dir = Path(__file__).parent.parent.parent
        data_dir = base_dir / 'data'
        data_dir.mkdir(exist_ok=True)
        return data_dir / 'trading_bot.db'


def get_log_level() -> str:
    """Get log level from environment or use default"""
    return os.getenv('MT5_LOG_LEVEL', 'INFO').upper()


def is_debug_mode() -> bool:
    """Check if debug mode is enabled"""
    debug_env = os.getenv('MT5_DEBUG', 'false').lower()
    return debug_env in ('true', '1', 'yes', 'on')

