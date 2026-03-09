"""
Gold Trading Bot
Modern algorithmic trading bot specifically designed for XAUUSD (Gold)
"""
import sys
import time
import json
import signal
from datetime import datetime, date
from pathlib import Path
from typing import Optional, Dict, Any, List
import pandas as pd

# Setup project paths for imports (must be done before other imports)
base_dir = Path(__file__).parent
sys.path.insert(0, str(base_dir / 'src'))
from utils.env_config import setup_project_paths
setup_project_paths(base_dir)

try:
    import MetaTrader5 as mt5  # type: ignore
except ImportError:
    mt5 = None

from connection.mt5_connector import MT5Connector  # type: ignore
from data.market_data import MarketData  # type: ignore
from rules.market_regime_detector import MarketRegimeDetector, MarketRegime  # type: ignore
from rules.strategy_selector import StrategySelector, TradingStrategy  # type: ignore
from rules.news_filter import NewsFilter  # type: ignore
from rules.sentiment_analyzer import SentimentAnalyzer  # type: ignore
from rules.signal_engine import SignalEngine  # type: ignore
from rules.risk_manager import RiskManager  # type: ignore
from rules.trade_manager import TradeManager  # type: ignore
from execution.gold_order_manager import GoldOrderManager  # type: ignore
from analytics.trade_analytics import TradeAnalytics  # type: ignore
from utils.logger import TradingLogger  # type: ignore
from utils.env_config import (
    load_broker_config,
    get_broker_config_path,
    get_trading_rules_path,
    load_trading_rules_config
)  # type: ignore
from database.trade_db import TradeDatabase  # type: ignore


class GoldTradingBot:
    """Modern Gold trading bot with regime-aware strategies"""

    def __init__(self, broker_config_path: Optional[str] = None,
                 rules_config_path: Optional[str] = None):
        self.logger = TradingLogger("GoldTradingBot")
        self.running = False
        self.base_dir = Path(__file__).parent

        # Resolve config paths
        if broker_config_path is None:
            broker_config_path = get_broker_config_path(self.base_dir)
        else:
            broker_config_path = Path(broker_config_path)
            if not broker_config_path.is_absolute():
                broker_config_path = self.base_dir / broker_config_path
        
        if rules_config_path is None:
            rules_config_path = get_trading_rules_path(self.base_dir, 'trading_rules.json')
        else:
            rules_config_path = Path(rules_config_path)
            if not rules_config_path.is_absolute():
                rules_config_path = self.base_dir / rules_config_path

        # Load configurations with centralized utilities
        self.broker_config = load_broker_config(str(broker_config_path))
        try:
            self.rules_config = load_trading_rules_config(rules_config_path, self.base_dir)
        except (FileNotFoundError, ValueError) as e:
            self.logger.error(str(e))
            raise ValueError(f"Failed to load configuration files: {e}")

        if not self.broker_config or not self.rules_config:
            raise ValueError("Failed to load configuration files")

        # Initialize components
        self.connector = MT5Connector(str(broker_config_path), self.logger)
        self.market_data = MarketData(self.connector)

        # Gold-specific components
        news_api_key = self.broker_config.get('newsapi_key', '')
        alpha_vantage_key = self.broker_config.get('alpha_vantage_key', '')
        self.news_filter = NewsFilter(news_api_key)
        self.sentiment_analyzer = SentimentAnalyzer(news_api_key, alpha_vantage_key)
        self.regime_detector = MarketRegimeDetector(self.market_data)
        self.strategy_selector = StrategySelector(self.news_filter)
        self.signal_engine = SignalEngine(self.market_data, self.sentiment_analyzer)
        self.risk_manager = RiskManager(self.rules_config)
        self.trade_manager = TradeManager(self.connector, self.risk_manager)
        self.gold_order_manager = GoldOrderManager(self.connector)
        self.analytics = TradeAnalytics()

        # Database
        self.db = TradeDatabase()

        # Trading parameters
        self.symbol = "XAUUSD"  # Gold only
        self.check_interval = 60  # seconds

        # Daily tracking
        self.today = date.today()
        self.daily_trades = 0

        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        self.logger.info("Gold Trading Bot initialized")


    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info("Shutdown signal received")
        self.stop()

    def start(self):
        """Start the trading bot"""
        self.logger.info("Starting Gold Trading Bot...")

        if not self.connector.connect():
            self.logger.error("Failed to connect to MT5")
            return False

        self.running = True
        self.logger.info("Gold Trading Bot started successfully")

        try:
            while self.running:
                self._trading_loop()
                time.sleep(self.check_interval)

        except Exception as e:
            self.logger.error(f"Error in trading loop: {e}")
        finally:
            self._shutdown()

        return True

    def stop(self):
        """Stop the trading bot"""
        self.logger.info("Stopping Gold Trading Bot...")
        self.running = False

    def _trading_loop(self):
        """Main trading loop"""
        try:
            # Reset daily counters if new day
            if date.today() != self.today:
                self.today = date.today()
                self.daily_trades = 0
                self.logger.info("New trading day started")

            # Check if we should trade today
            if not self._should_trade_today():
                return

            # Detect market regime
            regime, regime_data = self.regime_detector.detect_regime()
            self.logger.info(f"Market regime: {regime.value} - {self.regime_detector.get_regime_description(regime)}")

            # Select strategy
            strategy = self.strategy_selector.select_strategy(regime)
            self.logger.info(f"Selected strategy: {strategy.value}")

            if strategy == TradingStrategy.NO_TRADE:
                self.logger.info("No trade conditions met")
                return

            # Generate signal
            signal, signal_data = self.signal_engine.generate_signal(strategy)

            if signal.name == "NO_SIGNAL":
                self.logger.info(f"No signal generated: {signal_data.get('reason', 'Unknown')}")
                return

            # Execute trade
            self._execute_trade(signal, signal_data, regime, strategy)

        except Exception as e:
            self.logger.error(f"Error in trading loop: {e}")

    def _should_trade_today(self) -> bool:
        """Check if trading should continue today"""
        daily_stats = {
            'trades': self.daily_trades,
            'losses': self._get_daily_losses(),
            'daily_loss_pct': self._get_daily_loss_pct()
        }

        return self.strategy_selector.should_trade_today(daily_stats)

    def _execute_trade(self, signal, signal_data: Dict, regime: MarketRegime, strategy: TradingStrategy):
        """Execute the trading signal"""
        try:
            direction = "buy" if signal.name == "BUY" else "sell"
            volume = signal_data.get("position_size", 0.01)  # Default micro lot
            entry_price = signal_data["entry_price"]
            stop_loss = signal_data["stop_loss"]
            take_profit = signal_data["take_profit"]

            # Open trade using trade manager
            ticket = self.trade_manager.open_trade(
                symbol=self.symbol,
                direction=direction,
                volume=volume,
                entry_price=entry_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                strategy_info={
                    "strategy": strategy.value,
                    "regime": regime.value,
                    "session": self._get_current_session(),
                    "signal_data": signal_data
                }
            )

            if ticket:
                self.daily_trades += 1
                self.logger.info(f"Trade opened: {direction.upper()} {volume} lots of {self.symbol} at {entry_price}")

                # Record in analytics
                self._record_trade_signal(signal_data, regime, strategy, ticket)

        except Exception as e:
            self.logger.error(f"Error executing trade: {e}")

    def _record_trade_signal(self, signal_data: Dict, regime: MarketRegime,
                           strategy: TradingStrategy, ticket: int):
        """Record trade signal in analytics"""
        try:
            analytics_data = {
                "ticket": ticket,
                "symbol": self.symbol,
                "strategy": strategy.value,
                "regime": regime.value,
                "session": self._get_current_session(),
                "direction": "buy" if signal_data.get("signal_type") == "BUY" else "sell",
                "entry_price": signal_data["entry_price"],
                "stop_loss": signal_data["stop_loss"],
                "take_profit": signal_data["take_profit"],
                "volume": signal_data.get("position_size", 0.01),
                "equilibrium_price": signal_data.get("equilibrium_price"),
                "volume_confirmed": signal_data.get("volume_confirmed", False),
                "rr_ratio": signal_data.get("rr_ratio", 0),
                "entry_spread": self.gold_order_manager.spread_history[-1] if self.gold_order_manager.spread_history else 0
            }

            # This would be called when trade actually opens
            # self.analytics.record_trade_signal(analytics_data)

        except Exception as e:
            self.logger.error(f"Error recording trade signal: {e}")

    def _get_current_session(self) -> str:
        """Get current trading session"""
        current_hour = datetime.now().hour

        if 7 <= current_hour < 10:
            return "london_open"
        elif 13 <= current_hour < 16:
            return "ny_open"
        elif 19 <= current_hour < 22:
            return "ny_kill_zone"
        elif 0 <= current_hour < 7:
            return "asian"
        else:
            return "other"

    def _get_daily_losses(self) -> int:
        """Get number of losses today"""
        # This would query the database or analytics
        return 0  # Placeholder

    def _get_daily_loss_pct(self) -> float:
        """Get daily loss percentage"""
        # This would calculate from account balance changes
        return 0.0  # Placeholder

    def manage_positions(self):
        """Manage open positions - exits, trailing stops, etc."""
        try:
            actions = self.trade_manager.manage_trades()

            for action in actions:
                self.logger.info(f"Trade action: {action}")

                # Record completed trades in analytics
                if action.get("action") in ["full_exit", "partial_exit"]:
                    self._record_completed_trade(action)

        except Exception as e:
            self.logger.error(f"Error managing positions: {e}")

    def _record_completed_trade(self, action: Dict):
        """Record completed trade in analytics"""
        try:
            ticket = action.get("ticket")
            if not ticket:
                return

            # Get trade details from trade manager
            trade_info = self.trade_manager.get_trade_status(ticket)
            if not trade_info:
                return

            # Calculate P&L and other metrics
            pnl = action.get("pnl", 0)
            is_win = pnl > 0

            analytics_data = {
                "ticket": ticket,
                "symbol": trade_info["symbol"],
                "strategy": trade_info["strategy"],
                "regime": trade_info.get("regime", "unknown"),
                "session": trade_info.get("session", "unknown"),
                "direction": trade_info["direction"],
                "entry_price": trade_info["entry_price"],
                "exit_price": action.get("exit_price", trade_info["entry_price"]),
                "stop_loss": trade_info["stop_loss"],
                "take_profit": trade_info["take_profit"],
                "volume": trade_info["original_volume"],
                "pnl": pnl,
                "commission": 0,  # Would get from MT5
                "swap": 0,  # Would get from MT5
                "exit_reason": action.get("reason", "unknown"),
                "hold_time_minutes": (datetime.now() - trade_info["open_time"]).total_seconds() / 60,
                "mae": 0,  # Would track during trade
                "mfe": 0,  # Would track during trade
                "is_win": is_win,
                "rr_ratio": trade_info.get("rr_ratio", 0),
                "execution_time_ms": 0  # Would get from order manager
            }

            self.analytics.record_trade(analytics_data)

        except Exception as e:
            self.logger.error(f"Error recording completed trade: {e}")

    def get_status(self) -> Dict:
        """Get bot status and performance metrics"""
        try:
            # Get account info
            account_info = self.connector.get_account_info()

            # Get performance summary
            perf_summary = self.analytics.get_performance_summary(days=30)

            # Get learning recommendations if enough data
            learning = self.analytics.get_learning_recommendations()

            # Get execution stats
            exec_stats = self.gold_order_manager.get_execution_stats()

            return {
                "bot_status": "running" if self.running else "stopped",
                "account_balance": account_info.get("balance", 0) if account_info else 0,
                "account_equity": account_info.get("equity", 0) if account_info else 0,
                "daily_trades": self.daily_trades,
                "performance_30d": perf_summary,
                "learning_ready": learning.get("ready_for_learning", False),
                "execution_stats": exec_stats,
                "last_update": datetime.now().isoformat()
            }

        except Exception as e:
            self.logger.error(f"Error getting status: {e}")
            return {"error": str(e)}

    def _shutdown(self):
        """Shutdown procedure"""
        self.logger.info("Shutting down Gold Trading Bot...")

        try:
            # Close all positions if configured to do so
            if self.rules_config.get("close_positions_on_shutdown", False):
                self.logger.info("Closing all open positions...")
                # Implementation would go here

            # Export final analytics report
            report_path = self.analytics.export_analysis_report()
            self.logger.info(f"Analytics report exported to: {report_path}")

        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")

        self.connector.disconnect()
        self.logger.info("Gold Trading Bot shutdown complete")


def main():
    """Main entry point"""
    bot = GoldTradingBot()

    try:
        if bot.start():
            print("Gold Trading Bot started successfully")
        else:
            print("Failed to start Gold Trading Bot")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\nShutting down...")
        bot.stop()

    except Exception as e:
        print(f"Error: {e}")
        bot.stop()
        sys.exit(1)


if __name__ == "__main__":
    main()