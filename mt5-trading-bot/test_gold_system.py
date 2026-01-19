"""
Test script for Gold Trading System
Tests all components without live trading
"""
import sys
from pathlib import Path
from datetime import datetime

# Add src to path
base_dir = Path(__file__).parent
sys.path.insert(0, str(base_dir / 'src'))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")

    try:
        from rules.market_regime_detector import MarketRegimeDetector, MarketRegime
        from rules.strategy_selector import StrategySelector, TradingStrategy
        from rules.news_filter import NewsFilter
        from rules.signal_engine import SignalEngine
        from rules.risk_manager import RiskManager
        from rules.trade_manager import TradeManager
        from execution.gold_order_manager import GoldOrderManager
        from analytics.trade_analytics import TradeAnalytics
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_regime_detector():
    """Test market regime detector"""
    print("\nTesting Market Regime Detector...")

    try:
        # Mock market data handler
        class MockMarketData:
            def get_rates(self, symbol, timeframe, count=1000, start_date=None):
                # Return mock data
                import pandas as pd
                import numpy as np

                dates = pd.date_range(start='2024-01-01', periods=100, freq='H')
                data = {
                    'open': np.random.uniform(1900, 2100, 100),
                    'high': np.random.uniform(1900, 2100, 100),
                    'low': np.random.uniform(1900, 2100, 100),
                    'close': np.random.uniform(1900, 2100, 100),
                    'tick_volume': np.random.uniform(1000, 10000, 100)
                }
                df = pd.DataFrame(data, index=dates)
                return df

        mock_data = MockMarketData()
        detector = MarketRegimeDetector(mock_data)

        regime, data = detector.detect_regime()
        print(f"✓ Detected regime: {regime.value}")
        print(f"  Data keys: {list(data.keys())}")
        return True

    except Exception as e:
        print(f"✗ Regime detector test failed: {e}")
        return False

def test_strategy_selector():
    """Test strategy selector"""
    print("\nTesting Strategy Selector...")

    try:
        from rules.market_regime_detector import MarketRegime

        # Mock news filter
        class MockNewsFilter:
            def is_news_event(self, time):
                return False

        news_filter = MockNewsFilter()
        selector = StrategySelector(news_filter)

        # Test different regimes
        for regime in [MarketRegime.RANGING, MarketRegime.TRENDING, MarketRegime.CHAOTIC]:
            strategy = selector.select_strategy(regime)
            print(f"✓ Regime {regime.value} -> Strategy {strategy.value}")

        return True

    except Exception as e:
        print(f"✗ Strategy selector test failed: {e}")
        return False

def test_risk_manager():
    """Test risk manager"""
    print("\nTesting Risk Manager...")

    try:
        config = {
            "max_risk_per_trade": 0.005,
            "max_daily_loss": 0.01,
            "max_trades_per_day": 2,
            "max_consecutive_losses": 2
        }

        risk_mgr = RiskManager(config)

        # Test daily limits
        allowed, reason = risk_mgr.check_gold_trading_limits(10000)
        print(f"✓ Trading allowed: {allowed}, Reason: {reason}")

        return True

    except Exception as e:
        print(f"✗ Risk manager test failed: {e}")
        return False

def test_analytics():
    """Test analytics module"""
    print("\nTesting Analytics...")

    try:
        analytics = TradeAnalytics()

        # Test with empty data
        summary = analytics.get_performance_summary(days=30)
        print(f"✓ Performance summary: {summary.get('total_trades', 0)} trades")

        # Test learning recommendations
        learning = analytics.get_learning_recommendations()
        print(f"✓ Learning ready: {learning.get('ready_for_learning', False)}")

        return True

    except Exception as e:
        print(f"✗ Analytics test failed: {e}")
        return False

def test_gold_order_manager():
    """Test Gold order manager"""
    print("\nTesting Gold Order Manager...")

    try:
        # Mock connector
        class MockConnector:
            def is_connected(self):
                return False

        connector = MockConnector()
        gold_mgr = GoldOrderManager(connector)

        # Test spread filtering (should work without live data)
        allowed, reason = gold_mgr.check_spread_filter()
        print(f"✓ Spread filter: {allowed}, Reason: {reason}")

        # Test execution stats
        stats = gold_mgr.get_execution_stats()
        print(f"✓ Execution stats: {stats}")

        return True

    except Exception as e:
        print(f"✗ Gold order manager test failed: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("=" * 50)
    print("GOLD TRADING SYSTEM TEST SUITE")
    print("=" * 50)

    tests = [
        ("Imports", test_imports),
        ("Regime Detector", test_regime_detector),
        ("Strategy Selector", test_strategy_selector),
        ("Risk Manager", test_risk_manager),
        ("Analytics", test_analytics),
        ("Gold Order Manager", test_gold_order_manager),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"FAILED: {test_name}")
        except Exception as e:
            print(f"ERROR in {test_name}: {e}")

    print("\n" + "=" * 50)
    print(f"TEST RESULTS: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Gold trading system is ready.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)