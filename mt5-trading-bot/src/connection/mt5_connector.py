"""
MT5 Connection Handler
Handles connection to MetaTrader 5 terminal
"""
import MetaTrader5 as mt5
import json
import os
import time
from pathlib import Path
from typing import Dict, Optional, Any

try:
    # Try relative import first (when used as module)
    from ..utils.env_config import load_broker_config
except ImportError:
    # Fallback to absolute import (when run as script)
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from utils.env_config import load_broker_config


class MT5Connector:
    """Manages connection to MT5 terminal"""
    
    def __init__(self, config_path: str, logger: Optional[Any] = None, 
                 connection_check_interval: int = 30, reconnect_max_attempts: int = 3):
        self.config_path = Path(config_path)
        self.logger = logger
        self.config = self.load_config()
        self.connected = False
        self.last_connection_check = 0
        self.connection_check_interval = connection_check_interval
        self.reconnect_max_attempts = reconnect_max_attempts
    
    def load_config(self) -> Dict:
        """Load broker configuration from environment variables or JSON file with validation
        
        Priority:
        1. Environment variables (MT5_LOGIN, MT5_PASSWORD, MT5_SERVER, etc.)
        2. Config file (for non-sensitive settings)
        
        Environment variables override config file values.
        """
        # Load from environment variables first, then config file
        config = load_broker_config(str(self.config_path))
        
        # Validate required fields
        required_fields = ['login', 'password', 'server']
        missing_fields = [field for field in required_fields if not config.get(field)]
        
        # Check if credentials are from environment (preferred) or config file
        using_env = bool(os.getenv('MT5_LOGIN') or os.getenv('MT5_PASSWORD') or os.getenv('MT5_SERVER'))
        
        if missing_fields and config.get('login', 0) != 0:  # Allow 0 login for testing
            error_msg = f"Missing required config fields: {', '.join(missing_fields)}"
            if using_env:
                error_msg += " (Environment variables not set)"
            else:
                error_msg += " (Set environment variables MT5_LOGIN, MT5_PASSWORD, MT5_SERVER for better security)"
            
            if self.logger:
                self.logger.warning(error_msg)
            else:
                print(f"Warning: {error_msg}")
        
        if using_env and self.logger:
            self.logger.info("Using credentials from environment variables (secure)")
        
        return config
    
    def connect(self) -> bool:
        """Initialize and connect to MT5 terminal"""
        # Initialize MT5
        mt5_path = self.config.get('path')
        if mt5_path is None or mt5_path == "":
            # Try to initialize without path (auto-detect)
            if not mt5.initialize():
                error_msg = f"MT5 initialization failed. Error: {mt5.last_error()}"
                if self.logger:
                    self.logger.error(error_msg)
                else:
                    print(error_msg)
                return False
        else:
            if not mt5.initialize(path=mt5_path):
                error_msg = f"MT5 initialization failed. Error: {mt5.last_error()}"
                if self.logger:
                    self.logger.error(error_msg)
                else:
                    print(error_msg)
                return False
        
        # Login if credentials provided
        login = self.config.get('login')
        password = self.config.get('password')
        if login and password:
            authorized = mt5.login(
                login=login,
                password=password,
                server=self.config.get('server', '')
            )
            if not authorized:
                error_msg = f"MT5 login failed. Error: {mt5.last_error()}"
                if self.logger:
                    self.logger.error(error_msg)
                else:
                    print(error_msg)
                mt5.shutdown()
                return False
        
        self.connected = True
        self.last_connection_check = time.time()
        success_msg = "✓ Connected to MT5 successfully"
        if self.logger:
            self.logger.info(success_msg)
        else:
            print(success_msg)
        return True
    
    def disconnect(self):
        """Disconnect from MT5"""
        mt5.shutdown()
        self.connected = False
        msg = "Disconnected from MT5"
        if self.logger:
            self.logger.info(msg)
        else:
            print(msg)
    
    def is_connected(self) -> bool:
        """Check if connected to MT5 (checks actual connection state)"""
        if not self.connected:
            return False
        
        # Periodically verify connection is still alive
        current_time = time.time()
        if current_time - self.last_connection_check > self.connection_check_interval:
            if not self._verify_connection():
                self.connected = False
                if self.logger:
                    self.logger.warning("Connection lost. Attempting to reconnect...")
                return self.reconnect()
            self.last_connection_check = current_time
        
        return True
    
    def _verify_connection(self) -> bool:
        """Verify MT5 connection is still active"""
        try:
            account_info = mt5.account_info()
            return account_info is not None
        except:
            return False
    
    def reconnect(self, max_attempts: Optional[int] = None) -> bool:
        """Attempt to reconnect to MT5"""
        if max_attempts is None:
            max_attempts = self.reconnect_max_attempts
        
        for attempt in range(max_attempts):
            if self.logger:
                self.logger.info(f"Reconnection attempt {attempt + 1}/{max_attempts}")
            else:
                print(f"Reconnection attempt {attempt + 1}/{max_attempts}")
            
            # Disconnect first
            try:
                mt5.shutdown()
            except:
                pass
            
            self.connected = False
            time.sleep(2)  # Wait before reconnecting
            
            if self.connect():
                if self.logger:
                    self.logger.info("Reconnected successfully")
                else:
                    print("Reconnected successfully")
                return True
        
        if self.logger:
            self.logger.error("Failed to reconnect after all attempts")
        else:
            print("Failed to reconnect after all attempts")
        return False
    
    def get_account_info(self) -> Optional[Dict]:
        """Get account information"""
        if not self.is_connected():
            return None
        
        account_info = mt5.account_info()
        if account_info is None:
            error_msg = f"Failed to get account info. Error: {mt5.last_error()}"
            if self.logger:
                self.logger.warning(error_msg)
            else:
                print(error_msg)
            # Try to reconnect
            if not self.reconnect():
                return None
            # Retry once after reconnection
            account_info = mt5.account_info()
            if account_info is None:
                return None
        
        return {
            'login': account_info.login,
            'balance': account_info.balance,
            'equity': account_info.equity,
            'margin': account_info.margin,
            'free_margin': account_info.margin_free,
            'margin_level': account_info.margin_level,
            'profit': account_info.profit,
            'currency': account_info.currency,
            'server': account_info.server,
            'leverage': account_info.leverage,
            'trade_allowed': account_info.trade_allowed,
            'trade_expert': account_info.trade_expert
        }
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict]:
        """Get symbol information"""
        if not self.is_connected():
            return None
        
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            error_msg = f"Symbol {symbol} not found. Error: {mt5.last_error()}"
            if self.logger:
                self.logger.warning(error_msg)
            else:
                print(error_msg)
            return None
        
        return {
            'name': symbol_info.name,
            'bid': symbol_info.bid,
            'ask': symbol_info.ask,
            'spread': symbol_info.spread,
            'point': symbol_info.point,
            'digits': symbol_info.digits,
            'volume_min': symbol_info.volume_min,
            'volume_max': symbol_info.volume_max,
            'volume_step': symbol_info.volume_step,
            'trade_mode': symbol_info.trade_mode,
            'trade_contract_size': symbol_info.trade_contract_size,
            'trade_tick_value': symbol_info.trade_tick_value,
            'trade_tick_size': symbol_info.trade_tick_size
        }
    
    def get_positions(self, symbol: Optional[str] = None) -> list:
        """Get open positions"""
        if not self.is_connected():
            return []
        
        if symbol:
            positions = mt5.positions_get(symbol=symbol)
        else:
            positions = mt5.positions_get()
        
        if positions is None:
            return []
        
        return [self._position_to_dict(pos) for pos in positions]
    
    def _position_to_dict(self, position) -> Dict:
        """Convert MT5 position object to dictionary"""
        return {
            'ticket': position.ticket,
            'symbol': position.symbol,
            'type': position.type,
            'volume': position.volume,
            'price_open': position.price_open,
            'price_current': position.price_current,
            'profit': position.profit,
            'swap': position.swap,
            'time': position.time,
            'time_update': position.time_update,
            'comment': position.comment
        }
    
    def get_orders(self) -> list:
        """Get pending orders"""
        if not self.is_connected():
            return []
        
        orders = mt5.orders_get()
        if orders is None:
            return []
        
        return [self._order_to_dict(order) for order in orders]
    
    def _order_to_dict(self, order) -> Dict:
        """Convert MT5 order object to dictionary"""
        return {
            'ticket': order.ticket,
            'symbol': order.symbol,
            'type': order.type,
            'volume_initial': order.volume_initial,
            'volume_current': order.volume_current,
            'price_open': order.price_open,
            'price_current': order.price_current,
            'time_setup': order.time_setup,
            'time_expiration': order.time_expiration,
            'comment': order.comment
        }

