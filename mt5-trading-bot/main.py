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

import MetaTrader5 as mt5
from connection.mt5_connector import MT5Connector
from data.market_data import MarketData
from rules.risk_manager import RiskManager
from rules.rule_engine import RuleEngine
from execution.order_manager import OrderManager
from utils.logger import TradingLogger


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
            rules_config_path = self.base_dir / 'config' / 'trading_rules.json'
        else:
            rules_config_path = Path(rules_config_path)
            if not rules_config_path.is_absolute():
                rules_config_path = self.base_dir / rules_config_path
        
        # Load configurations with validation
        self.broker_config = self.load_config(broker_config_path)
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
        
        # Trading parameters
        self.symbol = self.broker_config.get('symbol', 'EURUSD')
        self.timeframe = self.broker_config.get('timeframe', 'M15')
        # Get check interval from config, default to 60 seconds
        self.check_interval = self.rules_config.get('check_interval_seconds', 60)
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def load_config(self, config_path: Path) -> Dict[str, Any]:
        """Load configuration from JSON file with validation"""
        try:
            config_path = Path(config_path)
            if not config_path.exists():
                raise FileNotFoundError(f"Config file not found: {config_path}")
            
            with open(config_path, 'r') as f:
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
    
    def start(self):
        """Start the trading bot"""
        self.logger.info("=" * 60)
        self.logger.info("MT5 Algorithmic Trading Bot Starting...")
        self.logger.info("=" * 60)
        
        # Connect to MT5
        if not self.connector.connect():
            self.logger.error("Failed to connect to MT5. Exiting.")
            return
        
        # Display account info
        account_info = self.connector.get_account_info()
        if account_info:
            self.logger.info(f"Account: {account_info['login']}")
            self.logger.info(f"Balance: {account_info['balance']} {account_info['currency']}")
            self.logger.info(f"Server: {account_info['server']}")
            self.logger.info(f"Leverage: 1:{account_info['leverage']}")
        
        # Display symbol info
        symbol_info = self.connector.get_symbol_info(self.symbol)
        if symbol_info:
            self.logger.info(f"Trading Symbol: {self.symbol}")
            self.logger.info(f"Current Bid: {symbol_info['bid']}, Ask: {symbol_info['ask']}")
        
        self.running = True
        self.logger.info(f"Bot started. Monitoring {self.symbol} on {self.timeframe} timeframe")
        self.logger.info(f"Check interval: {self.check_interval} seconds")
        self.logger.info("-" * 60)
        
        # Main trading loop
        self.run()
    
    def run(self):
        """Main trading loop"""
        iteration = 0
        
        while self.running:
            try:
                iteration += 1
                self.logger.info(f"\n--- Iteration {iteration} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---")
                
                # Get account information
                account_info = self.connector.get_account_info()
                if not account_info:
                    self.logger.warning("Failed to get account info. Skipping iteration.")
                    time.sleep(self.check_interval)
                    continue
                
                # Get current positions
                positions = self.connector.get_positions(self.symbol)
                self.logger.info(f"Open positions: {len(positions)}")
                
                # Risk validation
                risk_validation = self.risk_manager.validate_trade(
                    account_info, positions, self.symbol
                )
                
                if not risk_validation['allowed']:
                    self.logger.warning(f"Trade not allowed: {', '.join(risk_validation['reasons'])}")
                    time.sleep(self.check_interval)
                    continue
                
                # Get market data
                df = self.market_data.get_rates(self.symbol, self.timeframe, 1000)
                if df is None or df.empty:
                    self.logger.warning("Failed to get market data. Skipping iteration.")
                    time.sleep(self.check_interval)
                    continue
                
                # Calculate indicators
                df = self.market_data.calculate_indicators(df)
                
                # Evaluate rules
                signals = self.rule_engine.evaluate_rules(df, account_info, positions)
                
                self.logger.info(f"Signal evaluation: {signals['reason']}")
                
                # Execute trades based on signals
                if signals['close_all']:
                    self.handle_close_all_signal()
                elif signals['buy'] and not signals['hold']:
                    self.handle_buy_signal(df, account_info, positions)
                elif signals['sell'] and not signals['hold']:
                    self.handle_sell_signal(df, account_info, positions)
                else:
                    self.logger.info("No trading action. Holding positions.")
                
                # Display risk summary
                risk_summary = self.risk_manager.get_risk_summary(account_info, positions)
                self.logger.info(f"Account Equity: {risk_summary['equity']:.2f}")
                self.logger.info(f"Daily P&L: {risk_summary['profit']:.2f} ({risk_summary['profit_pct']:.2f}%)")
                
                # Wait before next iteration
                time.sleep(self.check_interval)
                
            except KeyboardInterrupt:
                self.logger.info("Keyboard interrupt received")
                break
            except Exception as e:
                self.logger.error(f"Error in main loop: {e}", exc_info=True)
                time.sleep(self.check_interval)
        
        self.cleanup()
    
    def handle_trade_signal(self, is_buy: bool, df, account_info: Dict[str, Any], 
                           positions: List[Dict[str, Any]]) -> None:
        """Handle buy or sell signal (refactored to eliminate duplicate code)
        
        Args:
            is_buy: True for buy signal, False for sell signal
            df: Market data DataFrame
            account_info: Account information dictionary
            positions: List of current positions
        """
        signal_type = "BUY" if is_buy else "SELL"
        signal_emoji = "🟢" if is_buy else "🔴"
        self.logger.info(f"{signal_emoji} {signal_type} SIGNAL DETECTED")
        
        # Check if we already have a position of this type
        position_type = mt5.POSITION_TYPE_BUY if is_buy else mt5.POSITION_TYPE_SELL
        existing_positions = [p for p in positions if p.get('type') == position_type]
        if existing_positions:
            self.logger.info(f"Already have {signal_type.lower()} position. Skipping.")
            return
        
        # Get current price
        current_price_data = self.market_data.get_current_price(self.symbol)
        if not current_price_data:
            self.logger.error("Failed to get current price")
            return
        
        # Use ask for buy, bid for sell
        entry_price = current_price_data['ask'] if is_buy else current_price_data['bid']
        symbol_info = self.connector.get_symbol_info(self.symbol)
        
        if not symbol_info:
            self.logger.error("Failed to get symbol information")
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
            self.symbol,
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
        
        # Place order
        if is_buy:
            result = self.order_manager.place_buy_order(
                symbol=self.symbol,
                volume=lot_size,
                sl=stop_loss,
                tp=take_profit,
                comment="Bot Buy Signal"
            )
        else:
            result = self.order_manager.place_sell_order(
                symbol=self.symbol,
                volume=lot_size,
                sl=stop_loss,
                tp=take_profit,
                comment="Bot Sell Signal"
            )
        
        if result['success']:
            self.logger.info(f"✅ {signal_type} order executed successfully. Order: {result.get('order')}")
        else:
            self.logger.error(f"❌ {signal_type} order failed: {result.get('error')}")
    
    def handle_buy_signal(self, df, account_info, positions):
        """Handle buy signal (wrapper for backward compatibility)"""
        self.handle_trade_signal(is_buy=True, df=df, account_info=account_info, positions=positions)
    
    def handle_sell_signal(self, df, account_info, positions):
        """Handle sell signal (wrapper for backward compatibility)"""
        self.handle_trade_signal(is_buy=False, df=df, account_info=account_info, positions=positions)
    
    def handle_close_all_signal(self):
        """Handle close all positions signal"""
        self.logger.warning("⚠️ CLOSE ALL SIGNAL DETECTED")
        result = self.order_manager.close_all_positions(self.symbol)
        
        if result['success']:
            self.logger.info(f"✅ Closed {result['closed']} position(s)")
        else:
            self.logger.error(f"❌ Failed to close positions: {result.get('errors', [])}")
    
    def stop(self):
        """Stop the trading bot"""
        self.running = False
    
    def cleanup(self):
        """Cleanup resources"""
        self.logger.info("Cleaning up...")
        self.connector.disconnect()
        self.logger.info("Bot stopped.")


def main():
    """Main entry point"""
    bot = TradingBot()
    bot.start()


if __name__ == "__main__":
    main()

