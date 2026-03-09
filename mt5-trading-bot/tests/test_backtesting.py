"""Tests for backtesting integration and persistence."""

import tempfile
import unittest
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from database.trade_db import TradeDatabase

try:
    from backtesting.backtrader_engine import run_backtest

    BACKTESTING_IMPORT_OK = True
except ImportError:
    BACKTESTING_IMPORT_OK = False


class TestBacktestPersistence(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "test.db"
        self.db = TradeDatabase(db_path=self.db_path)

    def tearDown(self) -> None:
        self.db.close()
        self.tmp_dir.cleanup()

    def test_backtest_run_crud(self) -> None:
        run_id = self.db.create_backtest_run(
            {
                "strategy_name": "RuleStrategy",
                "symbol": "XAUUSD",
                "timeframe": "M15",
                "initial_cash": 10000,
                "config": {"rules_config": {"rules": []}},
            }
        )

        self.db.add_backtest_trade(
            run_id,
            {
                "side": "buy",
                "size": 1.0,
                "price": 1900.5,
                "pnl": 12.0,
                "pnl_pct": 0.63,
                "entry_time": "2024-01-01T00:00:00",
                "exit_time": "2024-01-01T01:00:00",
            },
        )
        self.db.complete_backtest_run(
            run_id,
            {
                "final_value": 10100,
                "total_return_pct": 1.0,
                "total_trades": 1,
                "winning_trades": 1,
                "losing_trades": 0,
                "win_rate": 100.0,
                "max_drawdown_pct": 0.2,
                "sharpe_ratio": 1.1,
            },
        )

        run = self.db.get_backtest_run(run_id)
        self.assertIsNotNone(run)
        self.assertEqual(run["status"], "completed")
        self.assertEqual(len(run["trades"]), 1)


@unittest.skipUnless(BACKTESTING_IMPORT_OK, "Backtesting deps are not installed")
class TestBacktestEngine(unittest.TestCase):
    def test_run_backtest_with_inline_data(self) -> None:
        payload = {
            "initial_cash": 10000,
            "stake": 1.0,
            "rules_config": {
                "rules": [
                    {
                        "name": "MA_Crossover",
                        "enabled": True,
                        "params": {"fast_period": 3, "slow_period": 5},
                    },
                    {
                        "name": "RSI_Oversold_Overbought",
                        "enabled": True,
                        "params": {"period": 5, "oversold": 30, "overbought": 70},
                    },
                    {
                        "name": "MACD_Crossover",
                        "enabled": True,
                        "params": {"fast_period": 3, "slow_period": 5, "signal_period": 2},
                    },
                ]
            },
            "ohlcv": [
                {"datetime": "2024-01-01T00:00:00", "open": 100, "high": 101, "low": 99, "close": 100, "volume": 10},
                {"datetime": "2024-01-01T01:00:00", "open": 100, "high": 102, "low": 99, "close": 101, "volume": 10},
                {"datetime": "2024-01-01T02:00:00", "open": 101, "high": 103, "low": 100, "close": 102, "volume": 10},
                {"datetime": "2024-01-01T03:00:00", "open": 102, "high": 104, "low": 101, "close": 103, "volume": 10},
                {"datetime": "2024-01-01T04:00:00", "open": 103, "high": 105, "low": 102, "close": 104, "volume": 10},
                {"datetime": "2024-01-01T05:00:00", "open": 104, "high": 106, "low": 103, "close": 103, "volume": 10},
                {"datetime": "2024-01-01T06:00:00", "open": 103, "high": 104, "low": 101, "close": 101, "volume": 10},
                {"datetime": "2024-01-01T07:00:00", "open": 101, "high": 102, "low": 99, "close": 100, "volume": 10},
                {"datetime": "2024-01-01T08:00:00", "open": 100, "high": 101, "low": 98, "close": 99, "volume": 10},
                {"datetime": "2024-01-01T09:00:00", "open": 99, "high": 100, "low": 97, "close": 98, "volume": 10},
                {"datetime": "2024-01-01T10:00:00", "open": 98, "high": 99, "low": 97, "close": 99, "volume": 10},
                {"datetime": "2024-01-01T11:00:00", "open": 99, "high": 101, "low": 98, "close": 100, "volume": 10},
                {"datetime": "2024-01-01T12:00:00", "open": 100, "high": 102, "low": 99, "close": 101, "volume": 10},
                {"datetime": "2024-01-01T13:00:00", "open": 101, "high": 103, "low": 100, "close": 102, "volume": 10},
                {"datetime": "2024-01-01T14:00:00", "open": 102, "high": 104, "low": 101, "close": 103, "volume": 10},
            ],
        }
        result = run_backtest(payload)
        self.assertIn("summary", result)
        self.assertIn("trades", result)


if __name__ == "__main__":
    unittest.main()

