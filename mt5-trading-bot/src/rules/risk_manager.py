"""
Risk Management Module
Handles position sizing, risk limits, and trade validation
"""
import MetaTrader5 as mt5
from typing import Dict, Optional


class RiskManager:
    """Manages risk parameters and position sizing"""
    
    def __init__(self, config: Dict):
        self.max_risk_per_trade = config.get('max_risk_per_trade', 0.02)  # 2% of account
        self.max_daily_loss = config.get('max_daily_loss', 0.05)  # 5% daily
        self.max_position_size = config.get('max_position_size', 0.1)  # 10% of account
        self.stop_loss_pips = config.get('stop_loss_pips', 50)
        self.take_profit_pips = config.get('take_profit_pips', 100)
        self.max_open_positions = config.get('max_open_positions', 3)
    
    def calculate_position_size(self, account_balance: float, entry_price: float, 
                               stop_loss_price: float, symbol: str, 
                               symbol_info: Optional[Dict] = None,
                               account_currency: Optional[str] = None) -> float:
        """Calculate position size based on risk percentage
        
        This method properly handles different instrument types and account currencies.
        """
        if symbol_info is None:
            return 0.0
        
        # Calculate risk amount in account currency
        risk_amount = account_balance * self.max_risk_per_trade
        
        # Calculate price difference
        price_diff = abs(entry_price - stop_loss_price)
        
        if price_diff == 0:
            return 0.0
        
        # Get symbol properties
        point = symbol_info.get('point', 0.0001)
        tick_value = symbol_info.get('trade_tick_value', 1.0)
        tick_size = symbol_info.get('trade_tick_size', point)
        contract_size = symbol_info.get('trade_contract_size', 100000)
        volume_step = symbol_info.get('volume_step', 0.01)
        volume_min = symbol_info.get('volume_min', 0.01)
        volume_max = symbol_info.get('volume_max', 100.0)
        
        # Calculate lot size
        # For forex: lot_size = risk_amount / (price_diff / point * tick_value)
        # For CFDs and other instruments: use contract_size and tick_value
        # tick_value is in deposit currency per lot per tick
        
        if tick_value > 0 and tick_size > 0:
            # Standard calculation: risk_amount / (price_diff_in_ticks * tick_value_per_lot)
            price_diff_in_ticks = price_diff / tick_size
            tick_value_per_lot = tick_value
            lot_size = risk_amount / (price_diff_in_ticks * tick_value_per_lot)
        else:
            # Fallback calculation using contract_size
            # This is a simplified calculation and may not be accurate for all instruments
            lot_size = risk_amount / (price_diff * contract_size)
        
        # Normalize to allowed lot sizes
        if volume_step > 0:
            lot_size = round(lot_size / volume_step) * volume_step
        else:
            lot_size = round(lot_size, 2)
        
        # Apply volume limits
        lot_size = max(volume_min, min(lot_size, volume_max))
        
        # Apply maximum position size limit (by account balance percentage)
        # Convert lot size to monetary value and check against max_position_size
        if contract_size > 0 and entry_price > 0:
            position_value = lot_size * contract_size * entry_price
            max_position_value = account_balance * self.max_position_size
            if position_value > max_position_value:
                # Reduce lot size to fit within max position size limit
                lot_size = (max_position_value / (contract_size * entry_price))
                # Renormalize
                if volume_step > 0:
                    lot_size = round(lot_size / volume_step) * volume_step
                lot_size = max(volume_min, min(lot_size, volume_max))
        
        return round(lot_size, 2)
    
    def calculate_stop_loss(self, entry_price: float, is_buy: bool, 
                           pips: Optional[int] = None, 
                           symbol_info: Optional[Dict] = None) -> float:
        """Calculate stop loss price using symbol-specific point value"""
        if pips is None:
            pips = self.stop_loss_pips
        
        # Use actual symbol point value instead of hardcoded 0.0001
        if symbol_info and 'point' in symbol_info:
            point = symbol_info['point']
        else:
            # Fallback to standard forex point if symbol_info not provided
            point = 0.0001
        
        stop_loss_distance = pips * point
        
        if is_buy:
            return entry_price - stop_loss_distance
        else:
            return entry_price + stop_loss_distance
    
    def calculate_take_profit(self, entry_price: float, is_buy: bool, 
                            pips: Optional[int] = None,
                            symbol_info: Optional[Dict] = None) -> float:
        """Calculate take profit price using symbol-specific point value"""
        if pips is None:
            pips = self.take_profit_pips
        
        # Use actual symbol point value instead of hardcoded 0.0001
        if symbol_info and 'point' in symbol_info:
            point = symbol_info['point']
        else:
            # Fallback to standard forex point if symbol_info not provided
            point = 0.0001
        
        take_profit_distance = pips * point
        
        if is_buy:
            return entry_price + take_profit_distance
        else:
            return entry_price - take_profit_distance
    
    def check_daily_loss_limit(self, account_info: Dict) -> bool:
        """Check if daily loss limit has been reached"""
        account_balance = account_info.get('balance', 0)
        daily_profit = account_info.get('profit', 0)
        
        if account_balance == 0:
            return False
        
        daily_loss_pct = abs(daily_profit) / account_balance if daily_profit < 0 else 0
        
        if daily_loss_pct >= self.max_daily_loss:
            # Note: RiskManager doesn't have logger, this should be logged by caller
            return False
        
        return True
    
    def check_max_positions(self, current_positions: list, symbol: Optional[str] = None) -> bool:
        """Check if maximum number of positions reached"""
        if symbol:
            positions = [p for p in current_positions if p.get('symbol') == symbol]
        else:
            positions = current_positions
        
        if len(positions) >= self.max_open_positions:
            # Note: RiskManager doesn't have logger, this should be logged by caller
            return False
        
        return True
    
    def validate_trade(self, account_info: Dict, current_positions: list, 
                      symbol: Optional[str] = None) -> Dict:
        """Validate if trade can be executed"""
        validation = {
            'allowed': True,
            'reasons': []
        }
        
        # Check daily loss limit
        if not self.check_daily_loss_limit(account_info):
            validation['allowed'] = False
            validation['reasons'].append('Daily loss limit reached')
        
        # Check max positions
        if not self.check_max_positions(current_positions, symbol):
            validation['allowed'] = False
            validation['reasons'].append('Maximum positions reached')
        
        # Check if trading is allowed
        if not account_info.get('trade_allowed', False):
            validation['allowed'] = False
            validation['reasons'].append('Trading not allowed on account')
        
        # Check margin
        free_margin = account_info.get('free_margin', 0)
        if free_margin <= 0:
            validation['allowed'] = False
            validation['reasons'].append('Insufficient free margin')
        
        return validation
    
    def get_risk_summary(self, account_info: Dict, positions: list) -> Dict:
        """Get risk summary for account"""
        balance = account_info.get('balance', 0)
        equity = account_info.get('equity', 0)
        margin = account_info.get('margin', 0)
        free_margin = account_info.get('free_margin', 0)
        profit = account_info.get('profit', 0)
        
        return {
            'balance': balance,
            'equity': equity,
            'margin': margin,
            'free_margin': free_margin,
            'profit': profit,
            'profit_pct': (profit / balance * 100) if balance > 0 else 0,
            'margin_level': account_info.get('margin_level', 0),
            'open_positions': len(positions),
            'max_positions': self.max_open_positions,
            'daily_loss_limit': self.max_daily_loss,
            'max_risk_per_trade': self.max_risk_per_trade
        }

