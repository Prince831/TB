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

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import MetaTrader5 as mt5
from connection.mt5_connector import MT5Connector
from data.market_data import MarketData
from rules.risk_manager import RiskManager
from rules.rule_engine import RuleEngine
from execution.order_manager import OrderManager
from utils.logger import TradingLogger


class TradingBot:
    """Main trading bot class"""
    
    def __init__(self, broker_config_path: str = 'config/broker_config.json',
                 rules_config_path: str = 'config/trading_rules.json'):
        self.logger = TradingLogger("TradingBot")
        self.running = False
        
        # Load configurations
        self.broker_config = self.load_config(broker_config_path)
        self.rules_config = self.load_config(rules_config_path)
        
        # Initialize components
        self.connector = MT5Connector(broker_config_path)
        self.market_data = MarketData(self.connector)
        self.risk_manager = RiskManager(self.rules_config)
        self.rule_engine = RuleEngine(self.rules_config)
        self.order_manager = OrderManager(self.connector, self.risk_manager)
        
        # Trading parameters
        self.symbol = self.broker_config.get('symbol', 'EURUSD')
        self.timeframe = self.broker_config.get('timeframe', 'M15')
        self.check_interval = 60  # Check every 60 seconds
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def load_config(self, config_path: str) -> dict:
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.error(f"Config file not found: {config_path}")
            return {}
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in {config_path}: {e}")
            return {}
    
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
    
    def handle_buy_signal(self, df, account_info, positions):
        """Handle buy signal"""
        self.logger.info("🟢 BUY SIGNAL DETECTED")
        
        # Check if we already have a buy position
        buy_positions = [p for p in positions if p.get('type') == mt5.POSITION_TYPE_BUY]
        if buy_positions:
            self.logger.info("Already have buy position. Skipping.")
            return
        
        # Get current price
        current_price_data = self.market_data.get_current_price(self.symbol)
        if not current_price_data:
            self.logger.error("Failed to get current price")
            return
        
        entry_price = current_price_data['ask']
        symbol_info = self.connector.get_symbol_info(self.symbol)
        
        # Calculate stop loss and take profit
        stop_loss = self.risk_manager.calculate_stop_loss(entry_price, is_buy=True)
        take_profit = self.risk_manager.calculate_take_profit(entry_price, is_buy=True)
        
        # Calculate position size
        lot_size = self.risk_manager.calculate_position_size(
            account_info['balance'],
            entry_price,
            stop_loss,
            self.symbol,
            symbol_info
        )
        
        if lot_size <= 0:
            self.logger.warning("Calculated lot size is 0 or negative. Skipping trade.")
            return
        
        self.logger.info(f"Entry Price: {entry_price}")
        self.logger.info(f"Stop Loss: {stop_loss}")
        self.logger.info(f"Take Profit: {take_profit}")
        self.logger.info(f"Lot Size: {lot_size}")
        
        # Place buy order
        result = self.order_manager.place_buy_order(
            symbol=self.symbol,
            volume=lot_size,
            sl=stop_loss,
            tp=take_profit,
            comment="Bot Buy Signal"
        )
        
        if result['success']:
            self.logger.info(f"✅ Buy order executed successfully. Order: {result.get('order')}")
        else:
            self.logger.error(f"❌ Buy order failed: {result.get('error')}")
    
    def handle_sell_signal(self, df, account_info, positions):
        """Handle sell signal"""
        self.logger.info("🔴 SELL SIGNAL DETECTED")
        
        # Check if we already have a sell position
        sell_positions = [p for p in positions if p.get('type') == mt5.POSITION_TYPE_SELL]
        if sell_positions:
            self.logger.info("Already have sell position. Skipping.")
            return
        
        # Get current price
        current_price_data = self.market_data.get_current_price(self.symbol)
        if not current_price_data:
            self.logger.error("Failed to get current price")
            return
        
        entry_price = current_price_data['bid']
        symbol_info = self.connector.get_symbol_info(self.symbol)
        
        # Calculate stop loss and take profit
        stop_loss = self.risk_manager.calculate_stop_loss(entry_price, is_buy=False)
        take_profit = self.risk_manager.calculate_take_profit(entry_price, is_buy=False)
        
        # Calculate position size
        lot_size = self.risk_manager.calculate_position_size(
            account_info['balance'],
            entry_price,
            stop_loss,
            self.symbol,
            symbol_info
        )
        
        if lot_size <= 0:
            self.logger.warning("Calculated lot size is 0 or negative. Skipping trade.")
            return
        
        self.logger.info(f"Entry Price: {entry_price}")
        self.logger.info(f"Stop Loss: {stop_loss}")
        self.logger.info(f"Take Profit: {take_profit}")
        self.logger.info(f"Lot Size: {lot_size}")
        
        # Place sell order
        result = self.order_manager.place_sell_order(
            symbol=self.symbol,
            volume=lot_size,
            sl=stop_loss,
            tp=take_profit,
            comment="Bot Sell Signal"
        )
        
        if result['success']:
            self.logger.info(f"✅ Sell order executed successfully. Order: {result.get('order')}")
        else:
            self.logger.error(f"❌ Sell order failed: {result.get('error')}")
    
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

