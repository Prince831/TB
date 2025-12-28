#!/usr/bin/env python3
"""
List available symbols from MT5 broker
Helps verify which symbols are available for trading
"""
import sys
from pathlib import Path

# Add src to path
base_dir = Path(__file__).parent
sys.path.insert(0, str(base_dir / 'src'))

try:
    import MetaTrader5 as mt5
    from connection.mt5_connector import MT5Connector
    from utils.logger import TradingLogger
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Make sure you're running this on Windows with MetaTrader5 installed")
    sys.exit(1)


def list_symbols(search_term: str = None):
    """List all available symbols from MT5"""
    logger = TradingLogger("SymbolLister")
    config_path = base_dir / 'config' / 'broker_config.json'
    
    if not config_path.exists():
        print(f"❌ Config file not found: {config_path}")
        print("Please configure your broker settings first.")
        return
    
    # Connect to MT5
    connector = MT5Connector(str(config_path), logger)
    if not connector.connect():
        print("❌ Failed to connect to MT5")
        print("Make sure MT5 terminal is running and logged in")
        return
    
    print("✓ Connected to MT5\n")
    print("=" * 80)
    print("AVAILABLE SYMBOLS")
    print("=" * 80)
    
    # Get all symbols
    symbols = mt5.symbols_get()
    if symbols is None or len(symbols) == 0:
        print("No symbols found")
        connector.disconnect()
        return
    
    # Filter by search term if provided
    if search_term:
        symbols = [s for s in symbols if search_term.upper() in s.name.upper()]
        print(f"\nSearching for: '{search_term}'")
        print(f"Found {len(symbols)} symbol(s)\n")
    
    # Display symbols
    print(f"\nTotal symbols available: {len(symbols)}\n")
    
    # Group by category (crypto, forex, etc.)
    crypto = [s for s in symbols if 'BTC' in s.name or 'ETH' in s.name or 'USDT' in s.name]
    forex = [s for s in symbols if len(s.name) == 6 and s.name[:3].isalpha() and s.name[3:].isalpha()]
    metals = [s for s in symbols if 'GOLD' in s.name.upper() or 'XAU' in s.name.upper() or 'XAG' in s.name.upper()]
    others = [s for s in symbols if s not in crypto + forex + metals]
    
    if crypto:
        print("\n📈 CRYPTOCURRENCIES:")
        for s in sorted(crypto, key=lambda x: x.name)[:20]:  # Show first 20
            visible = "✓" if s.visible else "✗"
            print(f"  {visible} {s.name:12s} - {s.description or 'N/A'}")
        if len(crypto) > 20:
            print(f"  ... and {len(crypto) - 20} more")
    
    if forex:
        print("\n💱 FOREX:")
        for s in sorted(forex, key=lambda x: x.name)[:20]:
            visible = "✓" if s.visible else "✗"
            print(f"  {visible} {s.name:12s} - {s.description or 'N/A'}")
        if len(forex) > 20:
            print(f"  ... and {len(forex) - 20} more")
    
    if metals:
        print("\n🥇 METALS:")
        for s in sorted(metals, key=lambda x: x.name):
            visible = "✓" if s.visible else "✗"
            print(f"  {visible} {s.name:12s} - {s.description or 'N/A'}")
    
    if others and not search_term:
        print("\n📊 OTHER INSTRUMENTS:")
        for s in sorted(others, key=lambda x: x.name)[:20]:
            visible = "✓" if s.visible else "✗"
            print(f"  {visible} {s.name:12s} - {s.description or 'N/A'}")
        if len(others) > 20:
            print(f"  ... and {len(others) - 20} more")
    
    # Check specific symbols
    print("\n" + "=" * 80)
    print("CHECKING COMMON SYMBOLS")
    print("=" * 80)
    
    common_symbols = ['BTCUSD', 'XAUUSD', 'EURUSD', 'GBPUSD', 'USDJPY', 'BTCUSDT', 'ETHUSD']
    for sym in common_symbols:
        symbol_info = mt5.symbol_info(sym)
        if symbol_info:
            status = "✓ AVAILABLE" if symbol_info.visible else "✗ Available but not in Market Watch"
            print(f"  {sym:12s}: {status}")
        else:
            print(f"  {sym:12s}: ✗ NOT FOUND")
    
    print("\n" + "=" * 80)
    print("💡 TIP: Symbols marked with ✗ need to be enabled in MT5 Market Watch")
    print("   Right-click in Market Watch > Show All, or drag symbol to Market Watch")
    print("=" * 80)
    
    connector.disconnect()


if __name__ == '__main__':
    search_term = sys.argv[1] if len(sys.argv) > 1 else None
    list_symbols(search_term)

