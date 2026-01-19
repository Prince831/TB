"""
Trade Manager
Handles advanced trade management with partial exits, break-even, and time-based exits
"""
import MetaTrader5 as mt5
from typing import Dict, Optional, List, Tuple
from datetime import datetime, timedelta
from enum import Enum


class ExitReason(Enum):
    PARTIAL_TP = "partial_take_profit"
    FULL_TP = "full_take_profit"
    STOP_LOSS = "stop_loss"
    BREAK_EVEN = "break_even"
    TIME_EXIT = "time_based_exit"
    MANUAL = "manual"


class TradeStatus(Enum):
    ACTIVE = "active"
    PARTIAL_EXIT = "partial_exit"
    CLOSED = "closed"


class TradeManager:
    """Manages trade execution and advanced exit logic"""

    def __init__(self, connector, risk_manager):
        self.connector = connector
        self.risk_manager = risk_manager

        # Trade tracking
        self.active_trades = {}  # ticket -> trade_info
        self.partial_exits = {}   # ticket -> exit_info

    def open_trade(self, symbol: str, direction: str, volume: float,
                  entry_price: float, stop_loss: float, take_profit: float,
                  strategy_info: Dict) -> Optional[int]:
        """
        Open a new trade with advanced management
        Returns ticket number if successful
        """
        if not self.connector.is_connected():
            return None

        # Validate trade
        account_info = self.connector.get_account_info()
        symbol_info = self.connector.get_symbol_info(symbol)

        if not account_info or not symbol_info:
            return None

        validation = self.risk_manager.validate_gold_trade(
            account_info, entry_price, stop_loss, symbol_info
        )

        if not validation['allowed']:
            print(f"Trade validation failed: {validation['reasons']}")
            return None

        # Adjust volume if needed
        volume = min(volume, validation['position_size'])

        # Open position
        order_type = mt5.ORDER_TYPE_BUY if direction == "buy" else mt5.ORDER_TYPE_SELL

        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": order_type,
            "price": entry_price,
            "sl": stop_loss,
            "tp": take_profit,
            "deviation": 20,
            "magic": 234000,
            "comment": f"Gold_{strategy_info.get('strategy', 'unknown')}",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_FOK,
        }

        result = mt5.order_send(request)

        if result.retcode == mt5.TRADE_RETCODE_DONE:
            ticket = result.order

            # Track trade
            trade_info = {
                "ticket": ticket,
                "symbol": symbol,
                "direction": direction,
                "volume": volume,
                "entry_price": entry_price,
                "stop_loss": stop_loss,
                "take_profit": take_profit,
                "strategy": strategy_info.get("strategy", "unknown"),
                "status": TradeStatus.ACTIVE,
                "open_time": datetime.now(),
                "partial_exits": [],
                "break_even_triggered": False,
                "time_exit_triggered": False,
                "original_volume": volume,
                "remaining_volume": volume
            }

            self.active_trades[ticket] = trade_info

            # Update risk manager daily stats
            self.risk_manager.update_daily_stats()

            return ticket

        return None

    def manage_trades(self) -> List[Dict]:
        """
        Manage all active trades - check for exits, partial profits, break-even
        Returns list of executed actions
        """
        actions_taken = []

        for ticket, trade in list(self.active_trades.items()):
            if trade["status"] == TradeStatus.CLOSED:
                continue

            # Get current position info
            position = self._get_position_info(ticket)
            if not position:
                continue

            current_price = position.price_current
            profit = position.profit

            # Check for partial take profit at 1R
            partial_action = self._check_partial_take_profit(trade, current_price, profit)
            if partial_action:
                actions_taken.append(partial_action)

            # Check for break-even trigger
            be_action = self._check_break_even_trigger(trade, current_price)
            if be_action:
                actions_taken.append(be_action)

            # Check for time-based exit
            time_action = self._check_time_based_exit(trade)
            if time_action:
                actions_taken.append(time_action)

            # Check for full exit conditions
            exit_action = self._check_full_exit_conditions(trade, current_price, profit)
            if exit_action:
                actions_taken.append(exit_action)

        return actions_taken

    def _check_partial_take_profit(self, trade: Dict, current_price: float, profit: float) -> Optional[Dict]:
        """Check if partial take profit should be triggered at 1R"""
        if trade.get("partial_tp_triggered", False):
            return None

        entry_price = trade["entry_price"]
        stop_loss = trade["stop_loss"]
        direction = trade["direction"]

        # Calculate 1R distance
        risk_distance = abs(entry_price - stop_loss)
        if risk_distance == 0:
            return None

        # Check if profit >= 1R
        if direction == "buy":
            target_price = entry_price + risk_distance
            if current_price >= target_price:
                return self._execute_partial_exit(trade, 0.5, "partial_tp_1r")  # Exit 50% at 1R
        else:
            target_price = entry_price - risk_distance
            if current_price <= target_price:
                return self._execute_partial_exit(trade, 0.5, "partial_tp_1r")  # Exit 50% at 1R

        return None

    def _check_break_even_trigger(self, trade: Dict, current_price: float) -> Optional[Dict]:
        """Check if break-even should be triggered"""
        if trade.get("break_even_triggered", True):  # Already triggered
            return None

        entry_price = trade["entry_price"]
        stop_loss = trade["stop_loss"]
        direction = trade["direction"]

        # Trigger break-even when price moves 1.5R in profit direction
        risk_distance = abs(entry_price - stop_loss)
        be_threshold = 1.5 * risk_distance

        if direction == "buy":
            if current_price >= entry_price + be_threshold:
                return self._move_to_break_even(trade)
        else:
            if current_price <= entry_price - be_threshold:
                return self._move_to_break_even(trade)

        return None

    def _check_time_based_exit(self, trade: Dict) -> Optional[Dict]:
        """Check if time-based exit should be triggered"""
        if trade.get("time_exit_triggered", False):
            return None

        open_time = trade["open_time"]
        strategy = trade.get("strategy", "")

        # Different time limits based on strategy
        if "liquidity_sweep" in strategy:
            time_limit_minutes = 180  # 3 hours
        elif "trend_pullback" in strategy:
            time_limit_minutes = 240  # 4 hours
        else:
            time_limit_minutes = 120  # 2 hours default

        if datetime.now() - open_time > timedelta(minutes=time_limit_minutes):
            return self._execute_full_exit(trade, ExitReason.TIME_EXIT)

        return None

    def _check_full_exit_conditions(self, trade: Dict, current_price: float, profit: float) -> Optional[Dict]:
        """Check for full exit conditions (stop loss, take profit)"""
        stop_loss = trade["stop_loss"]
        take_profit = trade["take_profit"]
        direction = trade["direction"]

        # Check stop loss
        if direction == "buy" and current_price <= stop_loss:
            return self._execute_full_exit(trade, ExitReason.STOP_LOSS)
        elif direction == "sell" and current_price >= stop_loss:
            return self._execute_full_exit(trade, ExitReason.STOP_LOSS)

        # Check take profit (remaining position)
        if direction == "buy" and current_price >= take_profit:
            return self._execute_full_exit(trade, ExitReason.FULL_TP)
        elif direction == "sell" and current_price <= take_profit:
            return self._execute_full_exit(trade, ExitReason.FULL_TP)

        return None

    def _execute_partial_exit(self, trade: Dict, exit_ratio: float, reason: str) -> Dict:
        """Execute partial exit of position"""
        ticket = trade["ticket"]
        remaining_volume = trade["remaining_volume"]
        exit_volume = remaining_volume * exit_ratio

        # Close partial position
        position = self._get_position_info(ticket)
        if not position:
            return {"action": "partial_exit_failed", "ticket": ticket, "reason": "position_not_found"}

        close_request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": trade["symbol"],
            "volume": exit_volume,
            "type": mt5.ORDER_TYPE_SELL if trade["direction"] == "buy" else mt5.ORDER_TYPE_BUY,
            "position": ticket,
            "price": position.price_current,
            "deviation": 20,
            "magic": 234000,
            "comment": f"Partial_{reason}",
        }

        result = mt5.order_send(close_request)

        if result.retcode == mt5.TRADE_RETCODE_DONE:
            # Update trade info
            trade["remaining_volume"] -= exit_volume
            trade["partial_exits"].append({
                "time": datetime.now(),
                "volume": exit_volume,
                "reason": reason,
                "price": position.price_current
            })

            if exit_ratio >= 1.0:
                trade["status"] = TradeStatus.CLOSED
            else:
                trade["status"] = TradeStatus.PARTIAL_EXIT

            # Move stop to break-even for remaining position
            if trade["remaining_volume"] > 0:
                self._move_to_break_even(trade)

            return {
                "action": "partial_exit",
                "ticket": ticket,
                "exit_volume": exit_volume,
                "remaining_volume": trade["remaining_volume"],
                "reason": reason
            }

        return {"action": "partial_exit_failed", "ticket": ticket, "error": result.retcode}

    def _execute_full_exit(self, trade: Dict, reason: ExitReason) -> Dict:
        """Execute full exit of position"""
        ticket = trade["ticket"]
        remaining_volume = trade["remaining_volume"]

        if remaining_volume <= 0:
            return {"action": "already_closed", "ticket": ticket}

        position = self._get_position_info(ticket)
        if not position:
            return {"action": "exit_failed", "ticket": ticket, "reason": "position_not_found"}

        close_request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": trade["symbol"],
            "volume": remaining_volume,
            "type": mt5.ORDER_TYPE_SELL if trade["direction"] == "buy" else mt5.ORDER_TYPE_BUY,
            "position": ticket,
            "price": position.price_current,
            "deviation": 20,
            "magic": 234000,
            "comment": f"Full_{reason.value}",
        }

        result = mt5.order_send(close_request)

        if result.retcode == mt5.TRADE_RETCODE_DONE:
            trade["status"] = TradeStatus.CLOSED
            trade["close_time"] = datetime.now()
            trade["exit_reason"] = reason.value

            # Update risk manager with trade result
            is_win = (reason == ExitReason.FULL_TP or reason == ExitReason.PARTIAL_TP)
            self.risk_manager.update_daily_stats(is_win)

            return {
                "action": "full_exit",
                "ticket": ticket,
                "volume": remaining_volume,
                "reason": reason.value,
                "is_win": is_win
            }

        return {"action": "exit_failed", "ticket": ticket, "error": result.retcode}

    def _move_to_break_even(self, trade: Dict) -> Dict:
        """Move stop loss to break-even"""
        if trade.get("break_even_triggered", False):
            return {"action": "break_even_already_set", "ticket": trade["ticket"]}

        ticket = trade["ticket"]
        entry_price = trade["entry_price"]

        # Modify position stop loss to entry price
        modify_request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "position": ticket,
            "sl": entry_price,
            "tp": trade["take_profit"]  # Keep original TP
        }

        result = mt5.order_send(modify_request)

        if result.retcode == mt5.TRADE_RETCODE_DONE:
            trade["stop_loss"] = entry_price
            trade["break_even_triggered"] = True
            return {"action": "break_even_set", "ticket": ticket}
        else:
            return {"action": "break_even_failed", "ticket": ticket, "error": result.retcode}

    def _get_position_info(self, ticket: int):
        """Get current position information"""
        positions = mt5.positions_get(ticket=ticket)
        return positions[0] if positions else None

    def get_trade_status(self, ticket: int) -> Optional[Dict]:
        """Get status of a specific trade"""
        return self.active_trades.get(ticket)

    def get_all_active_trades(self) -> List[Dict]:
        """Get all active trades"""
        return [trade for trade in self.active_trades.values()
                if trade["status"] != TradeStatus.CLOSED]

    def force_close_trade(self, ticket: int, reason: str = "manual") -> Dict:
        """Force close a trade"""
        trade = self.active_trades.get(ticket)
        if not trade:
            return {"action": "not_found", "ticket": ticket}

        return self._execute_full_exit(trade, ExitReason.MANUAL)

    def get_trade_performance(self, ticket: int) -> Optional[Dict]:
        """Get performance metrics for a closed trade"""
        trade = self.active_trades.get(ticket)
        if not trade or trade["status"] != TradeStatus.CLOSED:
            return None

        entry_price = trade["entry_price"]
        exit_price = trade.get("exit_price", entry_price)
        volume = trade["original_volume"]

        # Calculate P&L
        if trade["direction"] == "buy":
            pnl = (exit_price - entry_price) * volume * 100  # Gold contract size
        else:
            pnl = (entry_price - exit_price) * volume * 100

        # Calculate risk-reward
        risk = abs(entry_price - trade["stop_loss"]) * volume * 100
        rr_ratio = pnl / risk if risk > 0 else 0

        return {
            "ticket": ticket,
            "pnl": pnl,
            "rr_ratio": rr_ratio,
            "hold_time": trade.get("close_time", datetime.now()) - trade["open_time"],
            "exit_reason": trade.get("exit_reason", "unknown"),
            "strategy": trade["strategy"]
        }