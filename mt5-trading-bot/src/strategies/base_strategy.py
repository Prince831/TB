"""
Base Strategy Class
Abstract base class for trading strategies
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional
import pandas as pd


class BaseStrategy(ABC):
    """Base class for all trading strategies"""
    
    def __init__(self, name: str, config: Dict):
        self.name = name
        self.config = config
        self.enabled = config.get('enabled', True)
    
    @abstractmethod
    def generate_signal(self, market_data: pd.DataFrame, account_info: Dict, 
                       positions: list) -> Dict:
        """
        Generate trading signal based on strategy logic
        
        Returns:
            Dict with keys: 'action' (buy/sell/hold), 'confidence' (0-1), 'reason'
        """
        pass
    
    @abstractmethod
    def calculate_entry_price(self, market_data: pd.DataFrame, signal: Dict) -> float:
        """Calculate optimal entry price"""
        pass
    
    @abstractmethod
    def calculate_stop_loss(self, entry_price: float, market_data: pd.DataFrame, 
                          signal: Dict) -> float:
        """Calculate stop loss price"""
        pass
    
    @abstractmethod
    def calculate_take_profit(self, entry_price: float, market_data: pd.DataFrame, 
                            signal: Dict) -> float:
        """Calculate take profit price"""
        pass
    
    def is_enabled(self) -> bool:
        """Check if strategy is enabled"""
        return self.enabled
    
    def get_name(self) -> str:
        """Get strategy name"""
        return self.name

