"""
Order Manager
Handles order execution and position management
"""
try:
    import MetaTrader5 as mt5  # pyright: ignore[reportMissingImports]
    MT5_AVAILABLE = True
except ImportError:
    mt5 = None
    MT5_AVAILABLE = False
from typing import Dict, Optional
from datetime import datetime


class OrderManager:
    """Manages order execution and position management"""
    
    def __init__(self, connector, risk_manager, magic_number: int = 234000, 
                 order_deviation: int = 20):
        self.connector = connector
        self.risk_manager = risk_manager
        self.magic_number = magic_number  # Unique identifier for bot orders
        self.order_deviation = order_deviation  # Order deviation in points
    
    def _get_filling_mode(self, symbol_info):
        """Determine the appropriate filling mode for the symbol
        
        Returns the first supported filling mode, with preference:
        1. FOK (Fill or Kill)
        2. IOC (Immediate or Cancel)  
        3. RETURN (Return remaining)
        
        MT5 filling_mode is a bitmask. The bit values are:
        - 1 = SYMBOL_FILLING_FOK (Fill or Kill)
        - 2 = SYMBOL_FILLING_IOC (Immediate or Cancel)
        - 4 = SYMBOL_FILLING_RETURN (Return remaining)
        
        Note: MT5 module doesn't define SYMBOL_FILLING_* constants, so we use numeric values.
        """
        filling_mode_flags = symbol_info.filling_mode
        
        # Check each mode in order of preference using bitwise AND
        # FOK = 1
        if filling_mode_flags & 1:
            return mt5.ORDER_FILLING_FOK
        
        # IOC = 2
        if filling_mode_flags & 2:
            return mt5.ORDER_FILLING_IOC
        
        # RETURN = 4 (most brokers support this, so default to it)
        if filling_mode_flags & 4:
            return mt5.ORDER_FILLING_RETURN
        
        # Fallback: if no mode is detected, use RETURN (most common)
        return mt5.ORDER_FILLING_RETURN
    
    def place_order(self, symbol: str, order_type: int, volume: float, 
                   price: Optional[float] = None, sl: Optional[float] = None, 
                   tp: Optional[float] = None, comment: str = "") -> Dict:
        """Place a market or pending order"""
        if not self.connector.is_connected():
            return {'success': False, 'error': 'Not connected to MT5'}
        
        symbol_info = self.connector.get_symbol_info(symbol)
        if symbol_info is None:
            return {'success': False, 'error': f'Symbol {symbol} not found'}
        
        # Get current price if not provided
        if price is None:
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                return {'success': False, 'error': 'Failed to get current price'}
            
            if order_type == mt5.ORDER_TYPE_BUY:
                price = tick.ask
            else:
                price = tick.bid
        
        # Determine appropriate filling mode for the symbol
        # Check which filling modes are supported by the symbol
        symbol_info_obj = mt5.symbol_info(symbol)
        if symbol_info_obj is None:
            return {'success': False, 'error': f'Symbol {symbol} not found'}
        
        # Get filling mode
        filling_mode = self._get_filling_mode(symbol_info_obj)
        if filling_mode is None:
            return {'success': False, 'error': f'No supported filling mode for {symbol}'}
        
        # Prepare trade request
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": order_type,
            "price": price,
            "sl": sl if sl else 0,
            "tp": tp if tp else 0,
            "deviation": self.order_deviation,
            "magic": self.magic_number,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": filling_mode,
        }
        
        # Send order
        result = mt5.order_send(request)
        
        if result is None:
            return {
                'success': False,
                'error': f'Order send failed. Error: {mt5.last_error()}'
            }
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            return {
                'success': False,
                'error': f'Order failed. Retcode: {result.retcode}, Comment: {result.comment}',
                'retcode': result.retcode
            }
        
        return {
            'success': True,
            'order': result.order,
            'volume': result.volume,
            'price': result.price,
            'comment': result.comment,
            'request_id': result.request_id,
            'retcode': result.retcode
        }
    
    def place_buy_order(self, symbol: str, volume: float, sl: Optional[float] = None, 
                       tp: Optional[float] = None, comment: str = "Bot Buy") -> Dict:
        """Place a buy market order"""
        return self.place_order(
            symbol=symbol,
            order_type=mt5.ORDER_TYPE_BUY,
            volume=volume,
            sl=sl,
            tp=tp,
            comment=comment
        )
    
    def place_sell_order(self, symbol: str, volume: float, sl: Optional[float] = None, 
                        tp: Optional[float] = None, comment: str = "Bot Sell") -> Dict:
        """Place a sell market order"""
        return self.place_order(
            symbol=symbol,
            order_type=mt5.ORDER_TYPE_SELL,
            volume=volume,
            sl=sl,
            tp=tp,
            comment=comment
        )
    
    def close_position(self, ticket: int) -> Dict:
        """Close an open position by ticket"""
        if not self.connector.is_connected():
            return {'success': False, 'error': 'Not connected to MT5'}
        
        # Get all positions and find the one with matching ticket
        # Note: mt5.positions_get() does not accept ticket parameter
        all_positions = mt5.positions_get()
        if all_positions is None:
            return {'success': False, 'error': f'Failed to get positions. Error: {mt5.last_error()}'}
        
        position = None
        for pos in all_positions:
            if pos.ticket == ticket:
                position = pos
                break
        
        if position is None:
            return {'success': False, 'error': f'Position {ticket} not found'}
        
        symbol = position.symbol
        volume = position.volume
        
        # Determine opposite order type
        if position.type == mt5.POSITION_TYPE_BUY:
            order_type = mt5.ORDER_TYPE_SELL
        else:
            order_type = mt5.ORDER_TYPE_BUY
        
        # Get current price
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            return {'success': False, 'error': 'Failed to get current price'}
        
        price = tick.bid if order_type == mt5.ORDER_TYPE_SELL else tick.ask
        
        # Get appropriate filling mode for the symbol
        symbol_info_obj = mt5.symbol_info(symbol)
        if symbol_info_obj is None:
            return {'success': False, 'error': f'Symbol {symbol} not found'}
        
        filling_mode = self._get_filling_mode(symbol_info_obj)
        if filling_mode is None:
            return {'success': False, 'error': f'No supported filling mode for {symbol}'}
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": order_type,
            "position": ticket,
            "price": price,
            "deviation": self.order_deviation,
            "magic": self.magic_number,
            "comment": "Bot Close Position",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": filling_mode,
        }
        
        result = mt5.order_send(request)
        
        if result is None:
            return {
                'success': False,
                'error': f'Close order failed. Error: {mt5.last_error()}'
            }
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            return {
                'success': False,
                'error': f'Close failed. Retcode: {result.retcode}, Comment: {result.comment}',
                'retcode': result.retcode
            }
        
        return {
            'success': True,
            'order': result.order,
            'volume': result.volume,
            'price': result.price,
            'comment': result.comment
        }
    
    def close_all_positions(self, symbol: Optional[str] = None) -> Dict:
        """Close all open positions"""
        positions = self.connector.get_positions(symbol)
        
        if not positions:
            return {'success': True, 'closed': 0, 'message': 'No positions to close'}
        
        closed_count = 0
        errors = []
        
        for position in positions:
            result = self.close_position(position['ticket'])
            if result['success']:
                closed_count += 1
            else:
                errors.append(f"Position {position['ticket']}: {result.get('error', 'Unknown error')}")
        
        return {
            'success': closed_count > 0,
            'closed': closed_count,
            'total': len(positions),
            'errors': errors
        }
    
    def modify_position(self, ticket: int, sl: Optional[float] = None, 
                       tp: Optional[float] = None) -> Dict:
        """Modify stop loss and/or take profit of an open position"""
        if not self.connector.is_connected():
            return {'success': False, 'error': 'Not connected to MT5'}
        
        # Get all positions and find the one with matching ticket
        # Note: mt5.positions_get() does not accept ticket parameter
        all_positions = mt5.positions_get()
        if all_positions is None:
            return {'success': False, 'error': f'Failed to get positions. Error: {mt5.last_error()}'}
        
        position = None
        for pos in all_positions:
            if pos.ticket == ticket:
                position = pos
                break
        
        if position is None:
            return {'success': False, 'error': f'Position {ticket} not found'}
        
        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "symbol": position.symbol,
            "position": ticket,
            "sl": sl if sl else position.sl,
            "tp": tp if tp else position.tp,
        }
        
        result = mt5.order_send(request)
        
        if result is None:
            return {
                'success': False,
                'error': f'Modify failed. Error: {mt5.last_error()}'
            }
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            return {
                'success': False,
                'error': f'Modify failed. Retcode: {result.retcode}, Comment: {result.comment}',
                'retcode': result.retcode
            }
        
        return {
            'success': True,
            'order': result.order,
            'comment': result.comment
        }
    
    def get_positions_by_symbol(self, symbol: str) -> list:
        """Get all positions for a specific symbol"""
        return self.connector.get_positions(symbol)
    
    def get_total_profit(self, symbol: Optional[str] = None) -> float:
        """Get total profit from all positions or specific symbol"""
        positions = self.connector.get_positions(symbol)
        return sum(p.get('profit', 0) for p in positions)

