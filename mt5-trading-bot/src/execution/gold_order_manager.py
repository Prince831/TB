"""
Gold Order Manager
Enhanced order execution for Gold trading with low-latency, slippage control, and spread filtering
"""
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    mt5 = None
    MT5_AVAILABLE = False

import time
from typing import Dict, Optional, Tuple
from datetime import datetime
from statistics import mean


class GoldOrderManager:
    """Enhanced order manager for Gold trading"""

    def __init__(self, connector, magic_number: int = 234000):
        self.connector = connector
        self.magic_number = magic_number

        # Gold-specific execution parameters
        self.max_slippage_pips = 3  # Maximum slippage in pips (0.03 for XAUUSD)
        self.max_spread_ratio = 2.0  # Maximum spread as ratio of average spread
        self.spread_history = []  # Track spread history for filtering
        self.max_spread_history = 100  # Keep last 100 spread readings

        # Low-latency settings
        self.max_execution_time_ms = 500  # Maximum execution time in milliseconds
        self.retry_attempts = 2  # Number of retry attempts for failed orders

        # Gold symbol
        self.symbol = "XAUUSD"

    def check_spread_filter(self) -> Tuple[bool, str]:
        """
        Check if current spread is acceptable for Gold trading
        Returns: (allowed, reason)
        """
        if not self.connector.is_connected():
            return False, "Not connected to MT5"

        symbol_info = mt5.symbol_info(self.symbol)
        if not symbol_info:
            return False, f"Symbol {self.symbol} not available"

        current_spread = symbol_info.spread  # Spread in points

        # Convert spread to pips for Gold (point = 0.01 for XAUUSD)
        current_spread_pips = current_spread * symbol_info.point

        # Update spread history
        self.spread_history.append(current_spread_pips)
        if len(self.spread_history) > self.max_spread_history:
            self.spread_history.pop(0)

        # Need minimum history for filtering
        if len(self.spread_history) < 10:
            return True, "Building spread history"

        # Calculate average spread
        avg_spread = mean(self.spread_history)

        # Check if current spread is within acceptable range
        max_allowed_spread = avg_spread * self.max_spread_ratio

        if current_spread_pips > max_allowed_spread:
            return False, ".2f"

        return True, ".2f"

    def calculate_slippage_tolerance(self, order_type: int, requested_price: float) -> Tuple[float, int]:
        """
        Calculate slippage tolerance for Gold orders
        Returns: (max_price, deviation_points)
        """
        symbol_info = mt5.symbol_info(self.symbol)
        if not symbol_info:
            return requested_price, 20  # Default deviation

        # For Gold, slippage tolerance is 3 pips maximum
        max_slippage_points = self.max_slippage_pips / symbol_info.point

        if order_type == mt5.ORDER_TYPE_BUY:
            # For buy orders, we might slip higher
            max_price = requested_price + (max_slippage_points * symbol_info.point)
        else:
            # For sell orders, we might slip lower
            max_price = requested_price - (max_slippage_points * symbol_info.point)

        # Deviation in points (more conservative for Gold)
        deviation_points = int(max_slippage_points * 0.5)  # 50% of max slippage

        return max_price, deviation_points

    def execute_gold_order(self, order_type: int, volume: float,
                          entry_price: float, stop_loss: float,
                          take_profit: float, strategy_comment: str = "") -> Dict:
        """
        Execute order with Gold-specific optimizations
        """
        start_time = time.time()

        # Pre-execution checks
        spread_ok, spread_reason = self.check_spread_filter()
        if not spread_ok:
            return {
                'success': False,
                'error': f'Spread filter: {spread_reason}',
                'execution_time_ms': (time.time() - start_time) * 1000
            }

        # Calculate slippage tolerance
        max_price, deviation = self.calculate_slippage_tolerance(order_type, entry_price)

        # Prepare order request with Gold optimizations
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": volume,
            "type": order_type,
            "price": entry_price,
            "sl": stop_loss,
            "tp": take_profit,
            "deviation": deviation,  # Conservative deviation for Gold
            "magic": self.magic_number,
            "comment": f"Gold_{strategy_comment}",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_FOK,  # Fill or Kill for Gold
        }

        # Execute with retry logic
        for attempt in range(self.retry_attempts + 1):
            execution_start = time.time()

            result = mt5.order_send(request)

            execution_time = (time.time() - execution_start) * 1000

            if result and result.retcode == mt5.TRADE_RETCODE_DONE:
                # Check execution time
                if execution_time > self.max_execution_time_ms:
                    print(f"Warning: Slow execution ({execution_time:.1f}ms) for Gold order")

                return {
                    'success': True,
                    'ticket': result.order,
                    'price': result.price,
                    'volume': result.volume,
                    'execution_time_ms': execution_time,
                    'attempt': attempt + 1
                }

            # Check for slippage issues
            if result and result.retcode == mt5.TRADE_RETCODE_PRICE_CHANGED:
                # Price changed, try again with updated price
                if attempt < self.retry_attempts:
                    # Get fresh price
                    tick = mt5.symbol_info_tick(self.symbol)
                    if tick:
                        if order_type == mt5.ORDER_TYPE_BUY:
                            request["price"] = tick.ask
                        else:
                            request["price"] = tick.bid
                        continue

            # Other errors
            error_msg = f"Order failed (attempt {attempt + 1}): retcode {result.retcode if result else 'None'}"

            if attempt == self.retry_attempts:
                return {
                    'success': False,
                    'error': error_msg,
                    'execution_time_ms': (time.time() - start_time) * 1000,
                    'attempts': attempt + 1
                }

        return {
            'success': False,
            'error': 'Max retry attempts exceeded',
            'execution_time_ms': (time.time() - start_time) * 1000
        }

    def close_gold_position(self, ticket: int, volume: Optional[float] = None,
                           comment: str = "Gold_Close") -> Dict:
        """
        Close Gold position with execution monitoring
        """
        start_time = time.time()

        # Get position info
        positions = mt5.positions_get(ticket=ticket)
        if not positions:
            return {'success': False, 'error': f'Position {ticket} not found'}

        position = positions[0]

        # Use full volume if not specified
        if volume is None:
            volume = position.volume

        # Determine close type (opposite of position type)
        if position.type == mt5.POSITION_TYPE_BUY:
            close_type = mt5.ORDER_TYPE_SELL
            close_price = mt5.symbol_info_tick(self.symbol).bid
        else:
            close_type = mt5.ORDER_TYPE_BUY
            close_price = mt5.symbol_info_tick(self.symbol).ask

        # Calculate slippage tolerance for closing
        max_price, deviation = self.calculate_slippage_tolerance(close_type, close_price)

        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": volume,
            "type": close_type,
            "position": ticket,
            "price": close_price,
            "deviation": deviation,
            "magic": self.magic_number,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_FOK,
        }

        result = mt5.order_send(request)
        execution_time = (time.time() - start_time) * 1000

        if result and result.retcode == mt5.TRADE_RETCODE_DONE:
            return {
                'success': True,
                'ticket': ticket,
                'closed_volume': result.volume,
                'close_price': result.price,
                'execution_time_ms': execution_time
            }
        else:
            return {
                'success': False,
                'error': f'Close failed: retcode {result.retcode if result else "None"}',
                'execution_time_ms': execution_time
            }

    def modify_gold_position(self, ticket: int, stop_loss: Optional[float] = None,
                           take_profit: Optional[float] = None) -> Dict:
        """
        Modify Gold position SL/TP with validation
        """
        start_time = time.time()

        # Get position
        positions = mt5.positions_get(ticket=ticket)
        if not positions:
            return {'success': False, 'error': f'Position {ticket} not found'}

        position = positions[0]

        # Validate new levels
        if stop_loss:
            # For Gold, ensure minimum stop distance
            min_stop_distance = 0.5  # 0.5 pip minimum stop
            current_price = position.price_current

            if position.type == mt5.POSITION_TYPE_BUY:
                if stop_loss >= current_price - min_stop_distance:
                    return {'success': False, 'error': f'Stop loss too close to current price'}
            else:
                if stop_loss <= current_price + min_stop_distance:
                    return {'success': False, 'error': f'Stop loss too close to current price'}

        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "position": ticket,
            "sl": stop_loss if stop_loss else position.sl,
            "tp": take_profit if take_profit else position.tp,
        }

        result = mt5.order_send(request)
        execution_time = (time.time() - start_time) * 1000

        if result and result.retcode == mt5.TRADE_RETCODE_DONE:
            return {
                'success': True,
                'ticket': ticket,
                'new_sl': stop_loss,
                'new_tp': take_profit,
                'execution_time_ms': execution_time
            }
        else:
            return {
                'success': False,
                'error': f'Modify failed: retcode {result.retcode if result else "None"}',
                'execution_time_ms': execution_time
            }

    def get_execution_stats(self) -> Dict:
        """Get execution statistics for monitoring"""
        if not self.spread_history:
            return {'spread_history_count': 0}

        return {
            'spread_history_count': len(self.spread_history),
            'current_avg_spread': mean(self.spread_history) if self.spread_history else 0,
            'max_spread_ratio': self.max_spread_ratio,
            'max_slippage_pips': self.max_slippage_pips,
            'max_execution_time_ms': self.max_execution_time_ms
        }