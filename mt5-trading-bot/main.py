"""
MT5 Algorithmic Trading Bot
Main entry point for the trading bot
"""
import sys
import time
import json
import signal
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
import pandas as pd

# Add src to path (using absolute path from script location)
base_dir = Path(__file__).parent
sys.path.insert(0, str(base_dir / 'src'))

try:
    import MetaTrader5 as mt5  # type: ignore
except ImportError as e:
    mt5 = None
    print(f"MetaTrader5 not available on this platform: {e}")

try:
    from twilio.rest import Client  # type: ignore
except ImportError:
    Client = None
from connection.mt5_connector import MT5Connector  # type: ignore
from utils.env_config import load_broker_config  # type: ignore
from data.market_data import MarketData  # type: ignore
from rules.risk_manager import RiskManager  # type: ignore
from rules.rule_engine import RuleEngine  # type: ignore
from execution.order_manager import OrderManager  # type: ignore
try:
    from execution.gold_order_manager import GoldOrderManager  # type: ignore
    from rules.market_regime_detector import MarketRegimeDetector, MarketRegime  # type: ignore
    GOLD_SPECIALIZATION_AVAILABLE = True
except ImportError:
    GoldOrderManager = None
    MarketRegimeDetector = None
    MarketRegime = None
    GOLD_SPECIALIZATION_AVAILABLE = False
from utils.logger import TradingLogger  # type: ignore
from database.trade_db import TradeDatabase  # type: ignore


class TradingBot:
    """Main trading bot class"""
    
    def __init__(self, broker_config_path: Optional[str] = None,
                 rules_config_path: Optional[str] = None):
        self.logger = TradingLogger("TradingBot")
        self.running = False
        self.base_dir = Path(__file__).parent
        
        # Resolve config paths relative to script directory
        if broker_config_path is None:
            broker_config_path = self.base_dir / 'config' / 'broker_config.json'
        else:
            broker_config_path = Path(broker_config_path)
            if not broker_config_path.is_absolute():
                broker_config_path = self.base_dir / broker_config_path
        
        if rules_config_path is None:
            rules_config_path = self.base_dir / 'config' / 'trading_rules_simple.json'
        else:
            rules_config_path = Path(rules_config_path)
            if not rules_config_path.is_absolute():
                rules_config_path = self.base_dir / rules_config_path
        
        # Load configurations with validation
        self.broker_config = load_broker_config(str(broker_config_path))
        self.rules_config = self.load_config(rules_config_path)
        
        # Validate configurations
        if not self.broker_config:
            raise ValueError(f"Failed to load broker configuration from {broker_config_path}")
        if not self.rules_config:
            raise ValueError(f"Failed to load trading rules configuration from {rules_config_path}")
        
        # Initialize components with configurable parameters
        connection_check_interval = self.rules_config.get('connection_check_interval_seconds', 30)
        reconnect_max_attempts = self.rules_config.get('reconnect_max_attempts', 3)
        self.connector = MT5Connector(
            str(broker_config_path), 
            self.logger,
            connection_check_interval=connection_check_interval,
            reconnect_max_attempts=reconnect_max_attempts
        )
        self.market_data = MarketData(self.connector)
        self.risk_manager = RiskManager(self.rules_config)
        self.rule_engine = RuleEngine(self.rules_config)
        # Get order manager configuration from rules config
        magic_number = self.rules_config.get('magic_number', 234000)
        order_deviation = self.rules_config.get('order_deviation_points', 20)
        self.order_manager = OrderManager(
            self.connector,
            self.risk_manager,
            magic_number=magic_number,
            order_deviation=order_deviation
        )

        # Initialize gold-specific components if available and enabled
        gold_specialization_config = self.rules_config.get('gold_specialization', {})
        self.gold_specialization_enabled = gold_specialization_config.get('enabled', False) and GOLD_SPECIALIZATION_AVAILABLE

        if self.gold_specialization_enabled:
            self.gold_order_manager = GoldOrderManager(self.connector, magic_number=magic_number)
            self.regime_detector = MarketRegimeDetector(self.market_data)
            self.logger.info("Gold trading specialization components initialized")
        else:
            self.gold_order_manager = None
            self.regime_detector = None
            if gold_specialization_config.get('enabled', False) and not GOLD_SPECIALIZATION_AVAILABLE:
                self.logger.warning("Gold specialization enabled but modules not available")

        # Initialize database for trade history
        self.db = TradeDatabase()
        self.logger.info("Database initialized for trade history tracking")
        
        # Trading parameters - support multiple symbols
        # If 'symbols' array is provided, use it; otherwise fall back to single 'symbol'
        symbols_config = self.broker_config.get('symbols', None)
        if symbols_config and isinstance(symbols_config, list) and len(symbols_config) > 0:
            self.symbols = symbols_config
            self.symbol = self.symbols[0]  # Keep for backward compatibility
            self.logger.info(f"✓ Loaded {len(self.symbols)} symbol(s) from config: {', '.join(self.symbols)}")
        else:
            # Single symbol mode (backward compatible)
            single_symbol = self.broker_config.get('symbol', 'XAUUSD')
            self.symbols = [single_symbol]
            self.symbol = single_symbol
            self.logger.info(f"✓ Using single symbol mode: {self.symbol}")
        self.timeframes = self.broker_config.get('timeframes', ['M15'])
        if isinstance(self.timeframes, str):
            self.timeframes = [self.timeframes]
        self.notifications = self.broker_config.get('notifications', {})
        self.previous_session = None
        # Get check interval from config, default to 60 seconds
        self.check_interval = self.rules_config.get('check_interval_seconds', 60)
        
        # Track daily balance for performance metrics
        self.daily_starting_balance = None
        self.last_daily_metrics_update = None
        
        # Pyramiding configuration
        pyramiding_config = self.rules_config.get('pyramiding', {})
        self.pyramiding_enabled = pyramiding_config.get('enabled', False)
        self.pyramiding_min_profit_pips = pyramiding_config.get('min_profit_pips', 30)
        self.pyramiding_max_additions = pyramiding_config.get('max_additions', 2)
        self.pyramiding_addition_size_pct = pyramiding_config.get('addition_size_pct', 0.5)
        self.pyramiding_min_price_move_pips = pyramiding_config.get('min_price_move_pips', 20)
        
        # Trailing stop configuration
        trailing_config = self.rules_config.get('trailing_stop', {})
        self.trailing_stop_enabled = trailing_config.get('enabled', False)
        self.trailing_stop_pips = trailing_config.get('trailing_pips', 30)
        self.trailing_stop_activation_pips = trailing_config.get('activation_pips', 20)
        self.trailing_stop_step_pips = trailing_config.get('step_pips', 5)
        
        # Track position additions for pyramiding (ticket -> count of additions)
        self.position_additions = {}  # {ticket: addition_count}

        # Demo mode flag
        self.demo_mode = False

        # Store market data for correlation analysis
        self.market_data_cache = {}  # {symbol: df}

        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def load_config(self, config_path: Path) -> Dict[str, Any]:
        """Load configuration from JSON file with validation"""
        try:
            config_path = Path(config_path)
            if not config_path.exists():
                raise FileNotFoundError(f"Config file not found: {config_path}")

            with open(config_path, 'r', encoding='utf-8-sig') as f:
                config = json.load(f)

            if not isinstance(config, dict):
                raise ValueError(f"Config file {config_path} must contain a JSON object")

            return config
        except FileNotFoundError as e:
            self.logger.error(str(e))
            raise
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in {config_path}: {e}")
            raise
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info("Shutdown signal received. Stopping bot...")
        self.stop()
    
    def _sync_positions_to_database(self, symbol: Optional[str] = None):
        """Sync current MT5 positions to database and detect closed positions
        
        Args:
            symbol: Optional symbol to sync. If None, syncs all symbols.
            Note: When syncing per symbol, we still check all positions for closure detection.
        """
        try:
            # Get ALL positions from MT5 (to properly detect closed positions across symbols)
            all_mt5_positions = self.connector.get_positions()
            active_ticket_ids = {pos.get('ticket') for pos in all_mt5_positions}
            
            # Filter positions by symbol if specified
            if symbol:
                positions = [pos for pos in all_mt5_positions if pos.get('symbol') == symbol]
            else:
                positions = all_mt5_positions
            
            # Get positions from database that should be active
            db_positions = self.db.get_open_positions(symbol=symbol)
            
            # Update active positions
            for pos in positions:
                pos_symbol = pos.get('symbol') or symbol or self.symbol
                self.db.update_position({
                    'ticket': pos.get('ticket'),
                    'symbol': pos_symbol,
                    'order_type': 'BUY' if pos.get('type') == mt5.POSITION_TYPE_BUY else 'SELL',
                    'volume': pos.get('volume', 0),
                    'entry_price': pos.get('price_open', 0),
                    'current_price': pos.get('price_current', 0),
                    'stop_loss': pos.get('sl', 0),
                    'take_profit': pos.get('tp', 0),
                    'profit': pos.get('profit', 0),
                    'swap': pos.get('swap', 0),
                    'entry_time': datetime.fromtimestamp(pos.get('time', 0)) if pos.get('time') else datetime.now(),
                    'comment': pos.get('comment', ''),
                    'magic_number': pos.get('magic', self.order_manager.magic_number)
                })
            
            # Check for positions in database that are no longer active (closed by SL/TP)
            # Check ALL db positions, not just filtered by symbol, to catch all closures
            all_db_positions = self.db.get_open_positions()  # Get all, not filtered
            for db_pos in all_db_positions:
                ticket = db_pos.get('ticket')
                if ticket not in active_ticket_ids:
                    # Position was closed - update trade with exit info
                    try:
                        # Get deal history - use position parameter to get deals for this position
                        # Note: position identifier in deals is different from position ticket
                        # Get all recent deals and filter by position identifier
                        from_date = datetime.now().timestamp() - 86400  # Last 24 hours
                        all_deals = mt5.history_deals_get(from_date, datetime.now().timestamp())
                        
                        closing_deal = None
                        if all_deals and len(all_deals) > 0:
                            # Find deals related to this position ticket
                            # The position identifier in deals should match the position ticket
                            for deal in reversed(all_deals):
                                # Check if this deal closes the position (entry = OUT)
                                if deal.entry == mt5.DEAL_ENTRY_OUT and deal.position_id == ticket:
                                    closing_deal = deal
                                    break
                        
                        if closing_deal:
                            exit_price = closing_deal.price
                            profit = closing_deal.profit + closing_deal.swap  # Include swap in profit
                            self.db.update_trade_exit(
                                ticket=ticket,
                                exit_price=exit_price,
                                profit=profit,
                                exit_time=datetime.fromtimestamp(closing_deal.time)
                            )
                            self.logger.info(f"Position {ticket} closed. Exit price: {exit_price}, Profit: {profit:.2f}")
                        else:
                            # If no closing deal found, use position data from DB before deleting
                            # Calculate profit from entry/exit if we have the data
                            entry_price = db_pos.get('entry_price', 0)
                            current_price = db_pos.get('current_price', entry_price)
                            profit = db_pos.get('profit', 0) or 0
                            swap = db_pos.get('swap', 0) or 0
                            total_profit = profit + swap
                            
                            # Try to get current price from MT5 history if available
                            self.db.update_trade_exit(
                                ticket=ticket,
                                exit_price=current_price,
                                profit=total_profit,
                                exit_time=datetime.now()
                            )
                            self.logger.warning(f"Position {ticket} closed but no closing deal found. Using estimated profit: {total_profit:.2f}")
                        
                        # Remove from positions table
                        self.db.delete_position(ticket)
                        # Clean up pyramiding tracking
                        if ticket in self.position_additions:
                            del self.position_additions[ticket]
                        self.logger.info(f"Position {ticket} removed from positions table.")
                    except Exception as e:
                        self.logger.warning(f"Failed to update closed position {ticket}: {e}")
                        import traceback
                        self.logger.warning(traceback.format_exc())
        except Exception as e:
            self.logger.warning(f"Failed to sync positions to database: {e}")
            import traceback
            self.logger.warning(traceback.format_exc())
    
    def _update_daily_metrics(self, account_info: Dict[str, Any]):
        """Update daily performance metrics in database"""
        try:
            today = datetime.now().date()
            
            # Only update once per day or every hour
            if self.last_daily_metrics_update and \
               (datetime.now() - self.last_daily_metrics_update).total_seconds() < 3600:
                return
            
            # Get trade statistics for today (all symbols, not just self.symbol)
            start_of_day = datetime.combine(today, datetime.min.time())
            stats = self.db.get_trade_statistics(
                symbol=None,  # Get stats for all symbols
                start_date=start_of_day
            )
            
            starting_balance = self.daily_starting_balance or account_info.get('balance', 0)
            ending_balance = account_info.get('balance', 0)
            
            # Get total_loss from statistics (already calculated from losing trades)
            total_loss = stats.get('total_loss', 0) or 0
            
            # Calculate max drawdown from daily metrics history
            # Get all daily metrics to calculate drawdown
            daily_metrics_history = self.db.get_daily_metrics()
            max_drawdown = 0
            max_drawdown_pct = 0
            
            if daily_metrics_history:
                # Build equity curve from all historical metrics
                equity_curve = [starting_balance]  # Start with today's starting balance
                
                # Add all historical ending balances (sorted by date)
                sorted_metrics = sorted(daily_metrics_history, key=lambda x: str(x.get('date', '')))
                for metric in sorted_metrics:
                    equity_curve.append(metric.get('ending_balance', starting_balance))
                
                # Add current ending balance
                equity_curve.append(ending_balance)
                
                # Calculate maximum drawdown across entire equity curve
                peak = equity_curve[0]
                max_dd = 0
                max_dd_pct = 0
                
                for equity in equity_curve:
                    if equity > peak:
                        peak = equity
                    drawdown = peak - equity
                    if drawdown > max_dd:
                        max_dd = drawdown
                    if peak > 0:
                        dd_pct = (drawdown / peak) * 100
                        if dd_pct > max_dd_pct:
                            max_dd_pct = dd_pct
                
                max_drawdown = max_dd
                max_drawdown_pct = max_dd_pct
            
            # Also check if existing max_drawdown in stored metrics is larger
            # (to preserve maximum across all time)
            if daily_metrics_history:
                for metric in daily_metrics_history:
                    existing_dd = metric.get('max_drawdown', 0) or 0
                    existing_dd_pct = metric.get('max_drawdown_pct', 0) or 0
                    if existing_dd > max_drawdown:
                        max_drawdown = existing_dd
                    if existing_dd_pct > max_drawdown_pct:
                        max_drawdown_pct = existing_dd_pct
            
            # Update daily metrics
            metrics = {
                'total_trades': stats.get('total_trades', 0),
                'winning_trades': stats.get('winning_trades', 0),
                'losing_trades': stats.get('losing_trades', 0),
                'total_profit': stats.get('total_profit', 0),
                'total_loss': total_loss,
                'win_rate': stats.get('win_rate', 0),
                'profit_factor': stats.get('profit_factor', 0),
                'max_drawdown': max_drawdown,
                'max_drawdown_pct': max_drawdown_pct
            }
            
            self.db.update_daily_metrics(
                date=datetime.combine(today, datetime.min.time()),
                starting_balance=starting_balance,
                ending_balance=ending_balance,
                metrics=metrics
            )
            
            self.last_daily_metrics_update = datetime.now()
        except Exception as e:
            self.logger.warning(f"Failed to update daily metrics: {e}")
    
    def _update_trailing_stops(self, symbol: Optional[str] = None):
        """Update trailing stops for open positions
        
        Args:
            symbol: Optional symbol to process. If None, processes all symbols.
        """
        if not self.trailing_stop_enabled:
            return
        
        try:
            # Get positions for the symbol (or all if None)
            if symbol:
                positions = self.connector.get_positions(symbol)
            else:
                positions = self.connector.get_positions()
            
            for pos in positions:
                try:
                    ticket = pos.get('ticket')
                    pos_symbol = pos.get('symbol')
                    entry_price = pos.get('price_open', 0)
                    current_price = pos.get('price_current', 0)
                    current_sl = pos.get('sl', 0)
                    is_buy = pos.get('type') == mt5.POSITION_TYPE_BUY
                    
                    if entry_price == 0 or current_price == 0:
                        continue
                    
                    # Get symbol info for point calculation
                    symbol_info = self.connector.get_symbol_info(pos_symbol)
                    if not symbol_info:
                        continue
                    
                    point = symbol_info.get('point', 0.0001)
                    activation_distance = self.trailing_stop_activation_pips * point
                    trailing_distance = self.trailing_stop_pips * point
                    
                    # Calculate current profit in pips
                    if is_buy:
                        profit_pips = (current_price - entry_price) / point
                    else:
                        profit_pips = (entry_price - current_price) / point
                    
                    # Only activate trailing stop if position is in profit by activation amount
                    if profit_pips < self.trailing_stop_activation_pips:
                        continue
                    
                    # Calculate new stop loss
                    if is_buy:
                        new_sl = current_price - trailing_distance
                        # Only move SL up, never down
                        if new_sl > current_sl + (self.trailing_stop_step_pips * point):
                            result = self.order_manager.modify_position(ticket, sl=new_sl)
                            if result['success']:
                                self.logger.info(f"📍 Trailing stop updated for {pos_symbol} (ticket {ticket}): SL moved to {new_sl:.5f}")
                    else:
                        new_sl = current_price + trailing_distance
                        # Only move SL down, never up
                        if new_sl < current_sl - (self.trailing_stop_step_pips * point) or current_sl == 0:
                            result = self.order_manager.modify_position(ticket, sl=new_sl)
                            if result['success']:
                                self.logger.info(f"📍 Trailing stop updated for {pos_symbol} (ticket {ticket}): SL moved to {new_sl:.5f}")
                
                except Exception as e:
                    self.logger.warning(f"Failed to update trailing stop for position {pos.get('ticket')}: {e}")
        
        except Exception as e:
            self.logger.warning(f"Failed to update trailing stops: {e}")
    
    def _handle_pyramiding(self, symbol: str, account_info: Dict[str, Any], 
                          positions: List[Dict[str, Any]], df, signals: Dict[str, Any]):
        """Add to winning positions (pyramiding)
        
        Args:
            symbol: Trading symbol
            account_info: Account information
            positions: List of current positions for this symbol
            df: Market data DataFrame
            signals: Current trading signals
        """
        if not self.pyramiding_enabled:
            return
        
        try:
            # Only add to positions if we have a signal in the same direction
            if not signals.get('buy') and not signals.get('sell'):
                return
            
            for pos in positions:
                try:
                    ticket = pos.get('ticket')
                    pos_symbol = pos.get('symbol')
                    
                    # Only process positions for the current symbol
                    if pos_symbol != symbol:
                        continue
                    
                    # Check if position already has maximum additions
                    addition_count = self.position_additions.get(ticket, 0)
                    if addition_count >= self.pyramiding_max_additions:
                        continue
                    
                    entry_price = pos.get('price_open', 0)
                    current_price = pos.get('price_current', 0)
                    is_buy = pos.get('type') == mt5.POSITION_TYPE_BUY
                    current_profit = pos.get('profit', 0)
                    current_volume = pos.get('volume', 0)
                    
                    if entry_price == 0 or current_price == 0:
                        continue
                    
                    # Get symbol info
                    symbol_info = self.connector.get_symbol_info(pos_symbol)
                    if not symbol_info:
                        continue
                    
                    point = symbol_info.get('point', 0.0001)
                    
                    # Calculate profit in pips
                    if is_buy:
                        profit_pips = (current_price - entry_price) / point
                        price_move_pips = (current_price - entry_price) / point
                    else:
                        profit_pips = (entry_price - current_price) / point
                        price_move_pips = (entry_price - current_price) / point
                    
                    # Check if position is profitable enough
                    if profit_pips < self.pyramiding_min_profit_pips:
                        continue
                    
                    # Check if price has moved enough from entry
                    if price_move_pips < self.pyramiding_min_price_move_pips:
                        continue
                    
                    # Check signal direction matches position direction
                    if is_buy and not signals.get('buy'):
                        continue
                    if not is_buy and not signals.get('sell'):
                        continue
                    
                    # Calculate addition size (percentage of original position)
                    addition_volume = current_volume * self.pyramiding_addition_size_pct
                    
                    # Get minimum volume step
                    volume_step = symbol_info.get('volume_step', 0.01)
                    volume_min = symbol_info.get('volume_min', 0.01)
                    
                    # Round to valid volume
                    addition_volume = max(volume_min, round(addition_volume / volume_step) * volume_step)
                    
                    # Risk check: ensure we don't exceed max position size
                    account_balance = account_info.get('balance', 0)
                    max_position_value = account_balance * self.risk_manager.max_position_size
                    
                    # Rough estimate: position value ≈ volume * current_price (for CFDs)
                    # This is a simplified check - actual calculation depends on contract size
                    estimated_position_value = (current_volume + addition_volume) * current_price
                    if estimated_position_value > max_position_value * 1.5:  # 1.5x buffer for safety
                        self.logger.warning(f"Pyramiding skipped for {pos_symbol} (ticket {ticket}): Would exceed max position size")
                        continue
                    
                    # Place addition order
                    if is_buy:
                        result = self.order_manager.place_buy_order(
                            symbol=pos_symbol,
                            volume=addition_volume,
                            comment=f"Bot Pyramid Add {addition_count + 1}"
                        )
                    else:
                        result = self.order_manager.place_sell_order(
                            symbol=pos_symbol,
                            volume=addition_volume,
                            comment=f"Bot Pyramid Add {addition_count + 1}"
                        )
                    
                    if result['success']:
                        # Track addition
                        self.position_additions[ticket] = addition_count + 1
                        self.logger.info(f"📈 Pyramiding: Added {addition_volume} lots to {pos_symbol} position (ticket {ticket}, addition #{addition_count + 1})")
                    else:
                        self.logger.warning(f"Pyramiding failed for {pos_symbol} (ticket {ticket}): {result.get('error')}")
                
                except Exception as e:
                    self.logger.warning(f"Failed to process pyramiding for position {pos.get('ticket')}: {e}")
        
        except Exception as e:
            self.logger.warning(f"Failed to handle pyramiding: {e}")
    
    def start(self):
        """Start the trading bot"""
        self.logger.info("=" * 60)
        self.logger.info("MT5 Algorithmic Trading Bot Starting...")
        self.logger.info("=" * 60)
        
        # Connect to MT5
        if not self.connector.connect():
            self.logger.warning("Failed to connect to MT5. Running in demo mode with limited functionality.")
            self.demo_mode = True
        else:
            self.demo_mode = False
        
        # Display account info (skip in demo mode)
        if not self.demo_mode:
            account_info = self.connector.get_account_info()
            if account_info:
                self.logger.info(f"Account: {account_info['login']}")
                self.logger.info(f"Balance: {account_info['balance']} {account_info['currency']}")
                self.logger.info(f"Server: {account_info['server']}")
                self.logger.info(f"Leverage: 1:{account_info['leverage']}")
                # Store daily starting balance for performance tracking
                self.daily_starting_balance = account_info['balance']
            else:
                self.logger.warning("Could not retrieve account info")
        else:
            self.logger.info("Demo mode: Skipping account info retrieval")
            self.daily_starting_balance = 10000  # Default demo balance
        
        # Validate and display symbol info for all symbols (skip in demo mode)
        if not self.demo_mode:
            self.logger.info(f"Trading Symbols: {', '.join(self.symbols)}")
            valid_symbols = []
            for symbol in self.symbols:
                symbol_info = self.connector.get_symbol_info(symbol)
                if symbol_info:
                    self.logger.info(f"  ✓ {symbol}: Bid: {symbol_info['bid']}, Ask: {symbol_info['ask']}")
                    valid_symbols.append(symbol)
                else:
                    self.logger.error(f"  ✗ {symbol}: NOT AVAILABLE in your broker")
                    self.logger.error(f"     → Symbol '{symbol}' not found or not enabled in MT5 Market Watch")
                    self.logger.error(f"     → Please check the symbol name or enable it in MT5 terminal")
                    self.logger.error(f"     → Bot will skip this symbol during trading")

            # Update symbols list to only include valid symbols
            if len(valid_symbols) < len(self.symbols):
                invalid_symbols = [s for s in self.symbols if s not in valid_symbols]
                self.logger.warning(f"Removing invalid symbols: {', '.join(invalid_symbols)}")
                self.symbols = valid_symbols

                if len(self.symbols) == 0:
                    raise ValueError("No valid symbols available! Please check your broker_config.json and MT5 Market Watch.")
        else:
            self.logger.info(f"Demo mode: Using configured symbols: {', '.join(self.symbols)}")
            valid_symbols = self.symbols  # Assume all symbols are valid in demo mode

        self.symbol = self.symbols[0] if self.symbols else None
        
        # Sync existing positions to database
        self._sync_positions_to_database()
        
        self.running = True
        symbols_str = ', '.join(self.symbols) if len(self.symbols) > 1 else self.symbols[0]
        timeframes_str = ', '.join(self.timeframes) if len(self.timeframes) > 1 else self.timeframes[0]
        self.logger.info(f"Bot started. Monitoring {symbols_str} on {timeframes_str} timeframe{'s' if len(self.timeframes) > 1 else ''}")
        self.logger.info(f"Check interval: {self.check_interval} seconds")
        self.logger.info("-" * 60)
        
        # Main trading loop
        self.run()
    
    def run(self):
        """Main trading loop - supports multiple symbols"""
        iteration = 0
        
        while self.running:
            try:
                iteration += 1
                self.logger.info(f"\n--- Iteration {iteration} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---")
                
                # Get account information (skip in demo mode)
                if not self.demo_mode:
                    account_info = self.connector.get_account_info()
                    if not account_info:
                        self.logger.warning("Failed to get account info. Skipping iteration.")
                        time.sleep(self.check_interval)
                        continue
                else:
                    # Simulate account info in demo mode
                    account_info = {
                        'balance': self.daily_starting_balance,
                        'equity': self.daily_starting_balance,
                        'currency': 'USD'
                    }
                
                # Always try to get positions and market data, fallback gracefully
                try:
                    all_positions = self.connector.get_positions()
                    # Sync positions to database
                    self._sync_positions_to_database(symbol=None)
                except Exception as e:
                    self.logger.warning(f"Failed to get positions from MT5: {e}")
                    all_positions = []

                # Get current trading session
                session = self.get_current_session()
                self.logger.info(f"Current trading session: {session}")

                # Send notification if session changed to active session
                if session != self.previous_session and session != "Off-hours":
                    self.send_session_notification(session)
                self.previous_session = session

                # Collect symbols needed for correlation analysis
                correlation_symbols = set()
                for rule in self.rules_config.get('rules', []):
                    if rule.get('type') == 'correlation' and rule.get('enabled', True):
                        rule_name = rule.get('name', '')
                        if rule_name == 'Gold_EURUSD_Correlation':
                            correlation_symbols.update(['XAUUSD', 'EURUSD'])

                # Fetch correlation data if needed
                correlation_data = {}
                if correlation_symbols:
                    self.logger.info(f"Fetching correlation data for symbols: {', '.join(correlation_symbols)}")
                    for corr_symbol in correlation_symbols:
                        try:
                            corr_df = self.market_data.get_rates(corr_symbol, timeframe, 1000)
                            if corr_df is not None and not corr_df.empty:
                                corr_df = self.market_data.calculate_indicators(corr_df)
                                correlation_data[corr_symbol] = corr_df
                                self.logger.info(f"Loaded correlation data for {corr_symbol}")
                            else:
                                # Create synthetic data for correlation
                                import numpy as np
                                dates = pd.date_range(end=pd.Timestamp.now(), periods=100, freq='15min')
                                if corr_symbol == 'XAUUSD':
                                    base_price = 2050
                                    volatility = 0.005
                                elif corr_symbol == 'EURUSD':
                                    base_price = 1.0850
                                    volatility = 0.002
                                else:
                                    base_price = 100.0
                                    volatility = 0.01

                                prices = base_price + np.random.normal(0, base_price * volatility, 100)
                                prices = np.maximum(prices, base_price * 0.95)

                                corr_df = pd.DataFrame({
                                    'open': prices,
                                    'high': prices * (1 + volatility/2),
                                    'low': prices * (1 - volatility/2),
                                    'close': prices,
                                    'tick_volume': np.random.randint(100, 1000, 100)
                                }, index=dates)
                                corr_df = self.market_data.calculate_indicators(corr_df)
                                correlation_data[corr_symbol] = corr_df
                                self.logger.info(f"Created synthetic correlation data for {corr_symbol}")
                        except Exception as e:
                            self.logger.warning(f"Failed to get correlation data for {corr_symbol}: {e}")

                # Process each symbol with real trading logic on all timeframes
                for timeframe in self.timeframes:
                    self.logger.info(f"\n--- Analyzing timeframe {timeframe} ---")
                    for symbol in self.symbols:
                        self.logger.info(f"  Processing {symbol} on {timeframe}")

                        # Get positions for this symbol
                        positions = [p for p in all_positions if p.get('symbol') == symbol] if all_positions else []
                        self.logger.info(f"Open positions for {symbol}: {len(positions)}")
                        self.logger.info(f"Total open positions: {len(all_positions) if all_positions else 0}")

                        # Risk validation
                        risk_validation = self.risk_manager.validate_trade(
                            account_info, all_positions if all_positions else [], symbol
                        )

                        if not risk_validation['allowed']:
                            self.logger.warning(f"Trade not allowed for {symbol}: {', '.join(risk_validation['reasons'])}")
                            continue

                        # Try to get real market data first
                        df = None
                        try:
                            df = self.market_data.get_rates(symbol, timeframe, 1000)
                            if df is not None and not df.empty:
                                df = self.market_data.calculate_indicators(df)
                                self.market_data_cache[(symbol, timeframe)] = df
                                self.logger.info(f"Successfully loaded real market data for {symbol}")
                            else:
                                raise Exception("No data returned")
                        except Exception as e:
                            self.logger.warning(f"Failed to get real market data for {symbol}: {e}")
                        # Create synthetic market data for rule evaluation
                        import numpy as np
                        dates = pd.date_range(end=pd.Timestamp.now(), periods=100, freq='15min')

                        # Generate realistic price data based on symbol
                        if symbol == 'XAUUSD':
                            base_price = 2050
                            volatility = 0.005
                        elif symbol == 'EURUSD':
                            base_price = 1.0850
                            volatility = 0.002
                        else:
                            base_price = 100.0
                            volatility = 0.01

                        prices = base_price + np.random.normal(0, base_price * volatility, 100)
                        prices = np.maximum(prices, base_price * 0.95)  # Prevent unrealistic prices

                        df = pd.DataFrame({
                            'open': prices,
                            'high': prices * (1 + volatility/2),
                            'low': prices * (1 - volatility/2),
                            'close': prices,
                            'tick_volume': np.random.randint(100, 1000, 100)
                        }, index=dates)
                        df = self.market_data.calculate_indicators(df)
                        self.market_data_cache[symbol] = df
                        self.logger.info(f"Using synthetic market data for {symbol} rule evaluation")

                        # Detect market regime for Gold trading
                        current_regime = None
                        regime_data = None
                        if symbol == "XAUUSD" and self.gold_specialization_enabled and self.regime_detector:
                            try:
                                current_regime, regime_data = self.regime_detector.detect_regime()
                                self.logger.info(f"XAUUSD Market Regime: {current_regime.value}")
                                if regime_data and 'error' not in regime_data:
                                    self.logger.info(f"Regime data: Trend strength: {regime_data.get('trend_strength', 'N/A'):.3f}, Volatility: {regime_data.get('volatility_ratio', 'N/A'):.3f}")
                            except Exception as e:
                                self.logger.warning(f"Failed to detect market regime: {e}")

                        # Evaluate rules with real logic
                        signals = self.rule_engine.evaluate_rules(df, account_info, positions, correlation_data, session)
                        self.logger.info(f"{symbol} - Signal evaluation: {signals['reason']}")
                        self.logger.info(f"{symbol} - Signals: buy={signals['buy']}, sell={signals['sell']}, hold={signals['hold']}, close_all={signals['close_all']}")

                    # Try to execute real trades
                    try:
                        # Update trailing stops for existing positions
                        self._update_trailing_stops(symbol=symbol)

                        # Handle pyramiding
                        self._handle_pyramiding(symbol, account_info, positions, df, signals)

                        # Execute trades based on signals
                        if signals['close_all']:
                            self.handle_close_all_signal()
                        elif signals['buy'] and not signals['hold']:
                            self.handle_buy_signal(df, account_info, positions, symbol=symbol)
                        elif signals['sell'] and not signals['hold']:
                            self.handle_sell_signal(df, account_info, positions, symbol=symbol)
                        else:
                            self.logger.info(f"{symbol} - No trading action. Holding positions.")
                    except Exception as e:
                        self.logger.error(f"Failed to execute trades for {symbol}: {e}")
                        self.logger.info(f"Signal was: {signals['reason']}")
                
                # Display risk summary (account-level)
                if not self.demo_mode:
                    all_positions = self.connector.get_positions()
                    risk_summary = self.risk_manager.get_risk_summary(account_info, all_positions)
                    self.logger.info(f"Account Equity: {risk_summary['equity']:.2f}")
                    self.logger.info(f"Daily P&L: {risk_summary['profit']:.2f} ({risk_summary['profit_pct']:.2f}%)")
                else:
                    self.logger.info(f"Demo Account Balance: {account_info['balance']:.2f} USD")
                    self.logger.info("Demo mode: Risk management simulation")

                # Update daily performance metrics (periodically)
                self._update_daily_metrics(account_info)
                
                # Wait before next iteration
                time.sleep(self.check_interval)
                
            except KeyboardInterrupt:
                self.logger.info("Keyboard interrupt received")
                break
            except Exception as e:
                import traceback
                self.logger.error(f"Error in main loop: {e}")
                self.logger.error(traceback.format_exc())
                time.sleep(self.check_interval)
        
        self.cleanup()
    
    def handle_trade_signal(self, is_buy: bool, df, account_info: Dict[str, Any], 
                           positions: List[Dict[str, Any]], symbol: Optional[str] = None) -> None:
        """Handle buy or sell signal (refactored to eliminate duplicate code)
        
        Args:
            is_buy: True for buy signal, False for sell signal
            df: Market data DataFrame
            account_info: Account information dictionary
            positions: List of current positions
            symbol: Trading symbol (if None, uses self.symbol for backward compatibility)
        """
        # Use provided symbol or fall back to self.symbol
        trading_symbol = symbol if symbol else self.symbol
        
        signal_type = "BUY" if is_buy else "SELL"
        signal_emoji = "🟢" if is_buy else "🔴"
        self.logger.info(f"{signal_emoji} {signal_type} SIGNAL DETECTED for {trading_symbol}")
        
        # Check if we already have a position of this type for this symbol
        position_type = mt5.POSITION_TYPE_BUY if is_buy else mt5.POSITION_TYPE_SELL
        existing_positions = [p for p in positions if p.get('type') == position_type and p.get('symbol') == trading_symbol]
        if existing_positions:
            self.logger.info(f"Already have {signal_type.lower()} position for {trading_symbol}. Skipping.")
            return
        
        # Get current price
        current_price_data = self.market_data.get_current_price(trading_symbol)
        if not current_price_data:
            self.logger.error("Failed to get current price")
            return
        
        # Use ask for buy, bid for sell
        entry_price = current_price_data['ask'] if is_buy else current_price_data['bid']
        symbol_info = self.connector.get_symbol_info(trading_symbol)
        
        if not symbol_info:
            self.logger.error(f"Failed to get symbol information for {trading_symbol}")
            return
        
        # Calculate stop loss and take profit (pass symbol_info for correct point value)
        stop_loss = self.risk_manager.calculate_stop_loss(
            entry_price, is_buy=is_buy, symbol_info=symbol_info
        )
        take_profit = self.risk_manager.calculate_take_profit(
            entry_price, is_buy=is_buy, symbol_info=symbol_info
        )
        
        # Calculate position size (pass account_currency for proper calculation)
        lot_size = self.risk_manager.calculate_position_size(
            account_info['balance'],
            entry_price,
            stop_loss,
            trading_symbol,
            symbol_info,
            account_info.get('currency')
        )
        
        if lot_size <= 0:
            self.logger.warning("Calculated lot size is 0 or negative. Skipping trade.")
            return
        
        self.logger.info(f"Entry Price: {entry_price}")
        self.logger.info(f"Stop Loss: {stop_loss}")
        self.logger.info(f"Take Profit: {take_profit}")
        self.logger.info(f"Lot Size: {lot_size}")
        
        # Place order - use gold-specific manager for XAUUSD if enabled
        if trading_symbol == "XAUUSD" and self.gold_specialization_enabled and self.gold_order_manager:
            # Use specialized gold order manager
            order_type = mt5.ORDER_TYPE_BUY if is_buy else mt5.ORDER_TYPE_SELL
            result = self.gold_order_manager.execute_gold_order(
                order_type=order_type,
                volume=lot_size,
                entry_price=entry_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                strategy_comment=f"Bot {signal_type} Signal"
            )
            self.logger.info(f"Used gold-specialized order execution for {trading_symbol}")
        else:
            # Use standard order manager
            if is_buy:
                result = self.order_manager.place_buy_order(
                    symbol=trading_symbol,
                    volume=lot_size,
                    sl=stop_loss,
                    tp=take_profit,
                    comment=f"Bot Buy Signal {trading_symbol}"
                )
            else:
                result = self.order_manager.place_sell_order(
                    symbol=trading_symbol,
                    volume=lot_size,
                    sl=stop_loss,
                    tp=take_profit,
                    comment=f"Bot Sell Signal {trading_symbol}"
                )
        
        if result['success']:
            order_ticket = result.get('order')
            order_comment = result.get('comment', f"Bot {signal_type} Signal")
            self.logger.info(f"✅ {signal_type} order executed successfully. Order: {order_ticket}")
            
            # Log trade to database
            try:
                # Note: result.get('order') returns the order/deal ticket
                # After execution, we can try to find the position, but if not found immediately,
                # we still log the trade with the values we have
                position_ticket = order_ticket
                
                # Try to get position details from MT5 to get the actual position ticket
                # Note: mt5.positions_get() does not accept ticket parameter
                # Get all positions and find the one matching our order (by magic number and symbol)
                all_positions = mt5.positions_get(symbol=trading_symbol)
                pos = None
                if all_positions:
                    # Find position with matching magic number (most reliable way to match)
                    for position in all_positions:
                        if position.magic == self.order_manager.magic_number:
                            # Get the most recent position (highest ticket) if multiple exist
                            if pos is None or position.ticket > pos.ticket:
                                pos = position
                    
                    # If found, use the position ticket (more accurate)
                    if pos:
                        position_ticket = pos.ticket
                
                # Log to trades table (as open trade, exit will be updated when closed)
                self.db.add_trade({
                    'ticket': position_ticket,
                    'symbol': trading_symbol,
                    'order_type': signal_type,
                    'volume': lot_size,
                    'entry_price': entry_price,
                    'stop_loss': stop_loss,
                    'take_profit': take_profit,
                    'profit': 0,  # Will be updated when closed
                    'entry_time': datetime.now(),
                    'comment': order_comment,
                    'magic_number': self.order_manager.magic_number
                })
                # Also track as open position
                self.db.update_position({
                    'ticket': position_ticket,
                    'symbol': trading_symbol,
                    'order_type': signal_type,
                    'volume': lot_size,
                    'entry_price': entry_price,
                    'current_price': entry_price,
                    'stop_loss': stop_loss,
                    'take_profit': take_profit,
                    'profit': 0,
                    'entry_time': datetime.now(),
                    'comment': order_comment,
                    'magic_number': self.order_manager.magic_number
                })
                self.logger.debug(f"Trade logged to database: ticket {position_ticket}")
            except Exception as e:
                self.logger.warning(f"Failed to log trade to database: {e}")
        else:
            self.logger.error(f"❌ {signal_type} order failed: {result.get('error')}")
    
    def handle_buy_signal(self, df, account_info, positions, symbol: Optional[str] = None):
        """Handle buy signal (wrapper for backward compatibility)"""
        self.handle_trade_signal(is_buy=True, df=df, account_info=account_info, positions=positions, symbol=symbol)
    
    def handle_sell_signal(self, df, account_info, positions, symbol: Optional[str] = None):
        """Handle sell signal (wrapper for backward compatibility)"""
        self.handle_trade_signal(is_buy=False, df=df, account_info=account_info, positions=positions, symbol=symbol)
    
    def handle_close_all_signal(self):
        """Handle close all positions signal"""
        self.logger.warning("⚠️ CLOSE ALL SIGNAL DETECTED")
        
        # Get positions before closing to update database
        positions_before = self.connector.get_positions(self.symbol)
        
        result = self.order_manager.close_all_positions(self.symbol)
        
        if result['success']:
            self.logger.info(f"✅ Closed {result['closed']} position(s)")
            
            # Update database - mark trades as closed
            try:
                for pos in positions_before:
                    ticket = pos.get('ticket')
                    # Get final deal details from MT5
                    deals = mt5.history_deals_get(ticket=ticket)
                    if deals and len(deals) > 0:
                        # Find the closing deal
                        closing_deal = None
                        for deal in reversed(deals):
                            if deal.entry == mt5.DEAL_ENTRY_OUT:
                                closing_deal = deal
                                break
                        
                        if closing_deal:
                            exit_price = closing_deal.price
                            profit = closing_deal.profit
                            # Update trade with exit info
                            self.db.update_trade_exit(
                                ticket=ticket,
                                exit_price=exit_price,
                                profit=profit,
                                exit_time=datetime.fromtimestamp(closing_deal.time)
                            )
                        # Remove from positions table
                        self.db.delete_position(ticket)
            except Exception as e:
                self.logger.warning(f"Failed to update database after closing positions: {e}")
        else:
            self.logger.error(f"❌ Failed to close positions: {result.get('errors', [])}")
    
    def stop(self):
        """Stop the trading bot"""
        self.running = False
    
    def cleanup(self):
        """Cleanup resources"""
        self.logger.info("Cleaning up...")
        
        # Final daily metrics update
        try:
            account_info = self.connector.get_account_info()
            if account_info:
                self._update_daily_metrics(account_info)
        except Exception as e:
            self.logger.warning(f"Failed to update final daily metrics: {e}")
        
        self.connector.disconnect()
        self.logger.info("Bot stopped.")

    def get_current_session(self) -> str:
        """Detect current trading session based on GMT time"""
        now = datetime.utcnow()
        hour = now.hour
        minute = now.minute

        current_time = hour + minute / 60.0

        if 0 <= current_time < 9:
            return "Asian"
        elif 7 <= current_time < 16:
            return "European"
        elif 13.5 <= current_time < 22:
            return "US"
        else:
            return "Off-hours"

    def send_session_notification(self, session: str):
        """Send SMS notification when a trading session opens"""
        if not self.notifications.get('enabled', False):
            return

        if Client is None:
            self.logger.warning("Twilio client not available, cannot send SMS")
            return

        try:
            client = Client(self.notifications['twilio_sid'], self.notifications['twilio_token'])
            message = client.messages.create(
                body=f"Trading session {session} is now open",
                from_=self.notifications['twilio_from'],
                to=self.notifications['phone_number']
            )
            self.logger.info(f"Session notification sent: {message.sid}")
        except Exception as e:
            self.logger.error(f"Failed to send session notification: {e}")


def main():
    """Main entry point"""
    bot = TradingBot()
    bot.start()


if __name__ == "__main__":
    main()
