"""
MT5 Connection Handler
Handles connection to MetaTrader 5 terminal
"""
import MetaTrader5 as mt5
import json
import os
from typing import Dict, Optional


class MT5Connector:
    """Manages connection to MT5 terminal"""
    
    def __init__(self, config_path: str = 'config/broker_config.json'):
        self.config_path = config_path
        self.config = self.load_config()
        self.connected = False
    
    def load_config(self) -> Dict:
        """Load broker configuration from JSON file"""
        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Config file not found: {self.config_path}")
            return {}
        except json.JSONDecodeError:
            print(f"Invalid JSON in config file: {self.config_path}")
            return {}
    
    def connect(self) -> bool:
        """Initialize and connect to MT5 terminal"""
        # Initialize MT5
        if not mt5.initialize(path=self.config.get('path')):
            print("MT5 initialization failed")
            print(f"Error: {mt5.last_error()}")
            return False
        
        # Login if credentials provided
        if self.config.get('login') and self.config.get('password'):
            authorized = mt5.login(
                login=self.config['login'],
                password=self.config['password'],
                server=self.config.get('server', '')
            )
            if not authorized:
                print(f"MT5 login failed. Error: {mt5.last_error()}")
                return False
        
        self.connected = True
        print("✓ Connected to MT5 successfully")
        return True
    
    def disconnect(self):
        """Disconnect from MT5"""
        mt5.shutdown()
        self.connected = False
        print("Disconnected from MT5")
    
    def is_connected(self) -> bool:
        """Check if connected to MT5"""
        return self.connected
    
    def get_account_info(self) -> Optional[Dict]:
        """Get account information"""
        if not self.connected:
            return None
        
        account_info = mt5.account_info()
        if account_info is None:
            print(f"Failed to get account info. Error: {mt5.last_error()}")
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
        if not self.connected:
            return None
        
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            print(f"Symbol {symbol} not found")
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
        if not self.connected:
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
        if not self.connected:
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

