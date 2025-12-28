#!/usr/bin/env python3
"""
Quick script to check which symbols are configured in broker_config.json
"""
import json
from pathlib import Path

def check_symbols():
    """Check configured symbols"""
    base_dir = Path(__file__).parent
    config_path = base_dir / 'config' / 'broker_config.json'
    
    if not config_path.exists():
        print(f"❌ Config file not found: {config_path}")
        print("\nPlease create the config file first.")
        return
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        print(f"✓ Config file found: {config_path}\n")
        print("=" * 60)
        print("SYMBOL CONFIGURATION")
        print("=" * 60)
        
        # Check for symbols array
        symbols = config.get('symbols', None)
        if symbols and isinstance(symbols, list):
            print(f"\n✓ Symbols array found: {symbols}")
            print(f"  → {len(symbols)} symbol(s) configured:")
            for i, symbol in enumerate(symbols, 1):
                print(f"    {i}. {symbol}")
        else:
            print("\n⚠ Symbols array not found or empty")
            
            # Check for single symbol
            symbol = config.get('symbol', None)
            if symbol:
                print(f"✓ Single symbol found: {symbol}")
                print("\n💡 To monitor multiple symbols, update your config:")
                print('   Change: "symbol": "XAUUSD"')
                print('   To:     "symbols": ["XAUUSD", "BTCUSD"]')
            else:
                print("❌ No symbol configured (using default: EURUSD)")
        
        print("\n" + "=" * 60)
        print("FULL CONFIG PREVIEW")
        print("=" * 60)
        print(f"Login: {config.get('login', 'NOT SET')}")
        print(f"Server: {config.get('server', 'NOT SET')}")
        print(f"Timeframe: {config.get('timeframe', 'NOT SET')}")
        if symbols:
            print(f"Symbols: {symbols}")
        else:
            print(f"Symbol: {config.get('symbol', 'NOT SET')}")
        
        print("\n" + "=" * 60)
        
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in config file: {e}")
    except Exception as e:
        print(f"❌ Error reading config: {e}")

if __name__ == '__main__':
    check_symbols()

