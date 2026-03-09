"""
Unit tests for RiskManager
"""
import unittest
from unittest.mock import Mock
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from rules.risk_manager import RiskManager


class TestRiskManager(unittest.TestCase):
    """Test cases for RiskManager"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.config = {
            'max_risk_per_trade': 0.02,
            'max_daily_loss': 0.05,
            'max_position_size': 0.1,
            'stop_loss_pips': 50,
            'take_profit_pips': 100,
            'max_open_positions': 3
        }
        self.risk_manager = RiskManager(self.config)
    
    def test_initialization(self):
        """Test RiskManager initialization"""
        self.assertEqual(self.risk_manager.max_risk_per_trade, 0.02)
        self.assertEqual(self.risk_manager.max_daily_loss, 0.05)
        self.assertEqual(self.risk_manager.stop_loss_pips, 50)
    
    def test_calculate_stop_loss_buy(self):
        """Test stop loss calculation for buy orders"""
        symbol_info = {'point': 0.0001}
        entry_price = 1.1000
        
        stop_loss = self.risk_manager.calculate_stop_loss(
            entry_price, is_buy=True, symbol_info=symbol_info
        )
        
        # For buy, SL should be below entry price
        # 50 pips * 0.0001 = 0.0050
        expected_sl = entry_price - (50 * 0.0001)
        self.assertAlmostEqual(stop_loss, expected_sl, places=5)
        self.assertLess(stop_loss, entry_price)
    
    def test_calculate_stop_loss_sell(self):
        """Test stop loss calculation for sell orders"""
        symbol_info = {'point': 0.0001}
        entry_price = 1.1000
        
        stop_loss = self.risk_manager.calculate_stop_loss(
            entry_price, is_buy=False, symbol_info=symbol_info
        )
        
        # For sell, SL should be above entry price
        expected_sl = entry_price + (50 * 0.0001)
        self.assertAlmostEqual(stop_loss, expected_sl, places=5)
        self.assertGreater(stop_loss, entry_price)
    
    def test_calculate_stop_loss_jpy_pair(self):
        """Test stop loss calculation for JPY pairs (different point value)"""
        symbol_info = {'point': 0.01}  # JPY pairs use 0.01
        entry_price = 110.50
        
        stop_loss = self.risk_manager.calculate_stop_loss(
            entry_price, is_buy=True, symbol_info=symbol_info
        )
        
        # 50 pips * 0.01 = 0.50
        expected_sl = entry_price - (50 * 0.01)
        self.assertAlmostEqual(stop_loss, expected_sl, places=3)
    
    def test_calculate_take_profit_buy(self):
        """Test take profit calculation for buy orders"""
        symbol_info = {'point': 0.0001}
        entry_price = 1.1000
        
        take_profit = self.risk_manager.calculate_take_profit(
            entry_price, is_buy=True, symbol_info=symbol_info
        )
        
        # For buy, TP should be above entry price
        expected_tp = entry_price + (100 * 0.0001)
        self.assertAlmostEqual(take_profit, expected_tp, places=5)
        self.assertGreater(take_profit, entry_price)

    def test_calculate_position_size_with_symbol_info(self):
        """Test position size calculation returns valid lot size"""
        symbol_info = {
            'point': 0.0001,
            'trade_tick_value': 10.0,
            'trade_tick_size': 0.0001,
            'trade_contract_size': 100000,
            'volume_step': 0.01,
            'volume_min': 0.01,
            'volume_max': 100.0
        }
        lot_size = self.risk_manager.calculate_position_size(
            account_balance=10000,
            entry_price=1.1000,
            stop_loss_price=1.0950,
            symbol='EURUSD',
            symbol_info=symbol_info
        )
        self.assertGreaterEqual(lot_size, 0.01)
        self.assertLessEqual(lot_size, 100.0)
    
    def test_validate_trade_allowed(self):
        """Test trade validation when trade is allowed"""
        account_info = {
            'balance': 10000,
            'profit': 100,
            'trade_allowed': True,
            'free_margin': 5000
        }
        positions = []
        
        result = self.risk_manager.validate_trade(account_info, positions)
        
        self.assertTrue(result['allowed'])
        self.assertEqual(len(result['reasons']), 0)
    
    def test_validate_trade_daily_loss_limit(self):
        """Test trade validation when daily loss limit is reached"""
        account_info = {
            'balance': 10000,
            'profit': -600,  # 6% loss (exceeds 5% limit)
            'trade_allowed': True,
            'free_margin': 5000
        }
        positions = []
        
        result = self.risk_manager.validate_trade(account_info, positions)
        
        self.assertFalse(result['allowed'])
        self.assertIn('Daily loss limit reached', result['reasons'])
    
    def test_validate_trade_max_positions(self):
        """Test trade validation when max positions reached"""
        account_info = {
            'balance': 10000,
            'profit': 0,
            'trade_allowed': True,
            'free_margin': 5000
        }
        positions = [
            {'ticket': 1, 'symbol': 'EURUSD'},
            {'ticket': 2, 'symbol': 'GBPUSD'},
            {'ticket': 3, 'symbol': 'USDJPY'}
        ]
        
        result = self.risk_manager.validate_trade(account_info, positions)
        
        self.assertFalse(result['allowed'])
        self.assertIn('Maximum positions reached', result['reasons'])
    
    def test_validate_trade_trading_not_allowed(self):
        """Test trade validation when trading is not allowed on account"""
        account_info = {
            'balance': 10000,
            'profit': 0,
            'trade_allowed': False,
            'free_margin': 5000
        }
        positions = []
        
        result = self.risk_manager.validate_trade(account_info, positions)
        
        self.assertFalse(result['allowed'])
        self.assertIn('Trading not allowed on account', result['reasons'])


if __name__ == '__main__':
    unittest.main()

