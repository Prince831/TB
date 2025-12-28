"""
Example Trading Strategy
Simple moving average crossover strategy
"""
import pandas as pd
from typing import Dict
from .base_strategy import BaseStrategy


class MovingAverageCrossoverStrategy(BaseStrategy):
    """Simple MA crossover strategy"""
    
    def __init__(self, config: Dict):
        super().__init__("MA_Crossover", config)
        self.fast_period = config.get('fast_period', 20)
        self.slow_period = config.get('slow_period', 50)
    
    def generate_signal(self, market_data: pd.DataFrame, account_info: Dict, 
                       positions: list) -> Dict:
        """Generate signal based on MA crossover"""
        if market_data.empty or len(market_data) < self.slow_period:
            return {'action': 'hold', 'confidence': 0, 'reason': 'Insufficient data'}
        
        # Get latest values
        latest = market_data.iloc[-1]
        prev = market_data.iloc[-2] if len(market_data) > 1 else latest
        
        # Get MA columns
        fast_col = f'SMA_{self.fast_period}'
        slow_col = f'SMA_{self.slow_period}'
        
        if fast_col not in market_data.columns or slow_col not in market_data.columns:
            return {'action': 'hold', 'confidence': 0, 'reason': 'MA indicators not available'}
        
        fast_ma = latest[fast_col]
        slow_ma = latest[slow_col]
        prev_fast = prev[fast_col]
        prev_slow = prev[slow_col]
        
        # Check for crossover
        if pd.notna(fast_ma) and pd.notna(slow_ma):
            # Bullish crossover
            if fast_ma > slow_ma and prev_fast <= prev_slow:
                return {
                    'action': 'buy',
                    'confidence': 0.7,
                    'reason': f'MA Crossover: {self.fast_period} crossed above {self.slow_period}'
                }
            # Bearish crossover
            elif fast_ma < slow_ma and prev_fast >= prev_slow:
                return {
                    'action': 'sell',
                    'confidence': 0.7,
                    'reason': f'MA Crossover: {self.fast_period} crossed below {self.slow_period}'
                }
        
        return {'action': 'hold', 'confidence': 0, 'reason': 'No crossover signal'}
    
    def calculate_entry_price(self, market_data: pd.DataFrame, signal: Dict) -> float:
        """Use current market price as entry"""
        if signal['action'] == 'buy':
            return market_data['close'].iloc[-1]  # Will use ask in actual execution
        else:
            return market_data['close'].iloc[-1]  # Will use bid in actual execution
    
    def calculate_stop_loss(self, entry_price: float, market_data: pd.DataFrame, 
                           signal: Dict) -> float:
        """Calculate stop loss based on ATR or fixed pips"""
        if 'ATR' in market_data.columns:
            atr = market_data['ATR'].iloc[-1]
            if pd.notna(atr) and atr > 0:
                if signal['action'] == 'buy':
                    return entry_price - (atr * 2)
                else:
                    return entry_price + (atr * 2)
        
        # Fallback to fixed pips
        pips = 50 * 0.0001
        if signal['action'] == 'buy':
            return entry_price - pips
        else:
            return entry_price + pips
    
    def calculate_take_profit(self, entry_price: float, market_data: pd.DataFrame, 
                             signal: Dict) -> float:
        """Calculate take profit (2:1 risk/reward)"""
        stop_loss = self.calculate_stop_loss(entry_price, market_data, signal)
        risk = abs(entry_price - stop_loss)
        
        if signal['action'] == 'buy':
            return entry_price + (risk * 2)
        else:
            return entry_price - (risk * 2)

