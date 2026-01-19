"""
MT5 Connection Test Script
Verifies MT5 connection and configuration
"""
import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import MetaTrader5 as mt5  # type: ignore
from connection.mt5_connector import MT5Connector  # type: ignore


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_success(message):
    """Print success message"""
    print(f"[SUCCESS] {message}")


def print_error(message):
    """Print error message"""
    print(f"[ERROR] {message}")


def print_info(message):
    """Print info message"""
    print(f"[INFO] {message}")


def test_mt5_installation():
    """Test if MT5 package is installed"""
    print_section("Testing MT5 Package Installation")
    
    try:
        import MetaTrader5 as mt5
        version = mt5.version()
        print_success(f"MT5 package installed: Version {version}")
        return True
    except ImportError:
        print_error("MT5 package not installed. Run: pip install MetaTrader5")
        return False


def test_mt5_terminal_connection(config):
    """Test connection to MT5 terminal"""
    print_section("Testing MT5 Terminal Connection")
    
    # Try to initialize MT5
    mt5_path = config.get('path', '')
    if mt5_path:
        print_info(f"Attempting to connect to MT5 at: {mt5_path}")
        initialized = mt5.initialize(path=mt5_path)
    else:
        print_info("Attempting to connect to MT5 (default path)")
        initialized = mt5.initialize()
    
    if not initialized:
        error = mt5.last_error()
        print_error(f"Failed to initialize MT5")
        print_error(f"Error code: {error[0]}")
        print_error(f"Error description: {error[1]}")
        print("\nTroubleshooting:")
        print("1. Make sure MT5 terminal is installed")
        print("2. Make sure MT5 terminal is running")
        print("3. Check the 'path' in broker_config.json")
        print("4. Try running MT5 terminal as administrator")
        return False
    
    print_success("MT5 terminal connected!")
    
    # Get terminal info
    terminal_info = mt5.terminal_info()
    if terminal_info:
        print_info(f"Terminal: {terminal_info.name}")
        print_info(f"Company: {terminal_info.company}")
        print_info(f"Path: {terminal_info.path}")
        print_info(f"Data Path: {terminal_info.data_path}")
        print_info(f"Common Path: {terminal_info.commondata_path}")

    
    return True


def test_mt5_login(config):
    """Test MT5 account login"""
    print_section("Testing MT5 Account Login")
    
    login = config.get('login')
    password = config.get('password')
    server = config.get('server', '')
    
    if not login or not password:
        print_error("Login credentials not found in config")
        print_info("Please add 'login' and 'password' to broker_config.json")
        return False
    
    print_info(f"Attempting to login...")
    print_info(f"Login: {login}")
    print_info(f"Server: {server}")
    
    authorized = mt5.login(login=login, password=password, server=server)
    
    if not authorized:
        error = mt5.last_error()
        print_error("Login failed!")
        print_error(f"Error code: {error[0]}")
        print_error(f"Error description: {error[1]}")
        print("\nTroubleshooting:")
        print("1. Verify login credentials are correct")
        print("2. Check server name matches exactly (case-sensitive)")
        print("3. Ensure account allows automated trading")
        print("4. Check if account is locked or suspended")
        return False
    
    print_success("Login successful!")
    return True


def test_account_info():
    """Test retrieving account information"""
    print_section("Account Information")
    
    account_info = mt5.account_info()
    if account_info is None:
        error = mt5.last_error()
        print_error(f"Failed to get account info: {error[1]}")
        return False
    
    print_success("Account information retrieved:")
    print(f"  Login: {account_info.login}")
    print(f"  Name: {account_info.name}")
    print(f"  Server: {account_info.server}")
    print(f"  Currency: {account_info.currency}")
    print(f"  Balance: {account_info.balance:.2f} {account_info.currency}")
    print(f"  Equity: {account_info.equity:.2f} {account_info.currency}")
    print(f"  Margin: {account_info.margin:.2f} {account_info.currency}")
    print(f"  Free Margin: {account_info.margin_free:.2f} {account_info.currency}")
    print(f"  Margin Level: {account_info.margin_level:.2f}%")
    print(f"  Leverage: 1:{account_info.leverage}")
    print(f"  Profit: {account_info.profit:.2f} {account_info.currency}")
    print(f"  Trade Allowed: {'Yes' if account_info.trade_allowed else 'No'}")
    print(f"  Trade Expert: {'Yes' if account_info.trade_expert else 'No'}")
    
    if not account_info.trade_allowed:
        print_error("⚠️  Trading is NOT allowed on this account!")
        print_info("Enable trading in MT5: Tools → Options → Expert Advisors")
    
    if not account_info.trade_expert:
        print_error("⚠️  Expert Advisors are NOT enabled!")
        print_info("Enable EAs in MT5: Tools → Options → Expert Advisors → Allow automated trading")
    
    return True


def test_symbol_info(config):
    """Test symbol information"""
    print_section("Symbol Information")
    
    symbol = config.get('symbol', 'EURUSD')
    print_info(f"Testing symbol: {symbol}")
    
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        print_error(f"Symbol {symbol} not found")
        print_info("Available symbols can be viewed in MT5 Market Watch")
        return False
    
    print_success(f"Symbol {symbol} found!")
    print(f"  Description: {symbol_info.description}")
    print(f"  Bid: {symbol_info.bid}")
    print(f"  Ask: {symbol_info.ask}")
    print(f"  Spread: {symbol_info.spread} points")
    print(f"  Digits: {symbol_info.digits}")
    print(f"  Point: {symbol_info.point}")
    print(f"  Volume Min: {symbol_info.volume_min}")
    print(f"  Volume Max: {symbol_info.volume_max}")
    print(f"  Volume Step: {symbol_info.volume_step}")
    print(f"  Trade Mode: {symbol_info.trade_mode}")
    print(f"  Contract Size: {symbol_info.trade_contract_size}")
    print(f"  Tick Value: {symbol_info.trade_tick_value}")
    print(f"  Tick Size: {symbol_info.trade_tick_size}")
    
    # Check if symbol is tradeable
    if symbol_info.trade_mode == mt5.SYMBOL_TRADE_MODE_DISABLED:
        print_error("⚠️  Trading is DISABLED for this symbol!")
    else:
        print_success("Symbol is tradeable")
    
    return True


def test_market_data(config):
    """Test fetching market data"""
    print_section("Market Data Test")
    
    symbol = config.get('symbol', 'EURUSD')
    timeframe_str = config.get('timeframe', 'M15')
    
    # Map timeframe string to MT5 constant
    timeframe_map = {
        'M1': mt5.TIMEFRAME_M1,
        'M5': mt5.TIMEFRAME_M5,
        'M15': mt5.TIMEFRAME_M15,
        'M30': mt5.TIMEFRAME_M30,
        'H1': mt5.TIMEFRAME_H1,
        'H4': mt5.TIMEFRAME_H4,
        'D1': mt5.TIMEFRAME_D1,
    }
    
    timeframe = timeframe_map.get(timeframe_str.upper(), mt5.TIMEFRAME_M15)
    
    print_info(f"Fetching rates for {symbol} on {timeframe_str} timeframe...")
    
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, 100)
    if rates is None:
        error = mt5.last_error()
        print_error(f"Failed to get rates: {error[1]}")
        return False
    
    print_success(f"Retrieved {len(rates)} bars")
    if len(rates) > 0:
        latest = rates[-1]
        print(f"  Latest bar time: {latest['time']}")
        print(f"  Open: {latest['open']}")
        print(f"  High: {latest['high']}")
        print(f"  Low: {latest['low']}")
        print(f"  Close: {latest['close']}")
        print(f"  Volume: {latest['tick_volume']}")
    
    return True


def test_positions():
    """Test retrieving positions"""
    print_section("Open Positions")
    
    positions = mt5.positions_get()
    if positions is None:
        error = mt5.last_error()
        print_error(f"Failed to get positions: {error[1]}")
        return False
    
    if len(positions) == 0:
        print_info("No open positions")
    else:
        print_success(f"Found {len(positions)} open position(s):")
        for pos in positions:
            print(f"  Ticket: {pos.ticket}")
            print(f"  Symbol: {pos.symbol}")
            print(f"  Type: {'BUY' if pos.type == mt5.POSITION_TYPE_BUY else 'SELL'}")
            print(f"  Volume: {pos.volume}")
            print(f"  Price Open: {pos.price_open}")
            print(f"  Price Current: {pos.price_current}")
            print(f"  Profit: {pos.profit}")
            print()
    
    return True


def test_connector_class(config_path, symbol='EURUSD'):
    """Test the MT5Connector class"""
    print_section("Testing MT5Connector Class")
    
    try:
        connector = MT5Connector(config_path)
        print_success("MT5Connector class instantiated")
        
        if connector.connect():
            print_success("Connection via MT5Connector successful")
            
            account_info = connector.get_account_info()
            if account_info:
                print_success("Account info retrieved via connector")
                print(f"  Balance: {account_info['balance']} {account_info['currency']}")
            
            symbol_info = connector.get_symbol_info(symbol)
            if symbol_info:
                print_success("Symbol info retrieved via connector")
            
            connector.disconnect()
            print_success("Disconnected successfully")
            return True
        else:
            print_error("Connection via MT5Connector failed")
            return False
    except Exception as e:
        print_error(f"Error testing connector: {e}")
        return False


def main():
    """Main test function"""
    print("\n" + "=" * 60)
    print("  MT5 CONNECTION TEST")
    print("=" * 60)
    
    # Load configuration using the same method as the main application
    from src.utils.env_config import load_broker_config
    config = load_broker_config('config/broker_config.json')

    if not config:
        print_error("No configuration found")
        print_info("Please set environment variables or create broker_config.json")
        print_info("Environment variables: MT5_LOGIN, MT5_PASSWORD, MT5_SERVER")
        return

    # Check if we have required credentials
    if not config.get('login') or not config.get('password'):
        print_error("MT5 credentials not found in configuration")
        print_info("Please set MT5_LOGIN and MT5_PASSWORD environment variables")
        print_info("Or create broker_config.json with login/password fields")
        return

    print_success("Configuration loaded successfully")
    
    # Run tests
    tests_passed = 0
    tests_total = 0
    
    # Test 1: Package installation
    tests_total += 1
    if test_mt5_installation():
        tests_passed += 1
    
    # Test 2: Terminal connection
    tests_total += 1
    if test_mt5_terminal_connection(config):
        tests_passed += 1
        
        # Test 3: Login
        tests_total += 1
        if test_mt5_login(config):
            tests_passed += 1
            
            # Test 4: Account info
            tests_total += 1
            if test_account_info():
                tests_passed += 1
            
            # Test 5: Symbol info
            tests_total += 1
            if test_symbol_info(config):
                tests_passed += 1
            
            # Test 6: Market data
            tests_total += 1
            if test_market_data(config):
                tests_passed += 1
            
            # Test 7: Positions
            tests_total += 1
            if test_positions():
                tests_passed += 1
            
            # Test 8: Connector class
            tests_total += 1
            if test_connector_class(None, config.get('symbol', 'EURUSD')):
                tests_passed += 1
    
    # Summary
    print_section("Test Summary")
    print(f"Tests passed: {tests_passed}/{tests_total}")
    
    if tests_passed == tests_total:
        print_success("All tests passed! ✅")
        print_success("Your MT5 connection is working correctly!")
        print_info("You can now run the trading bot with: python main.py")
    else:
        print_error("Some tests failed. Please fix the issues above.")
        print_info("Check the troubleshooting tips in the error messages")
    
    # Cleanup
    mt5.shutdown()
    print("\n" + "=" * 60)
    print("  Test Complete")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()

