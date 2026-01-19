#!/usr/bin/env python3
"""
Test MT5 connection with different approaches
"""
import MetaTrader5 as mt5
import os
import sys
from pathlib import Path

# Add src to path to import our modules
sys.path.insert(0, str(Path(__file__).parent / 'src'))

try:
    from utils.env_config import load_broker_config  # type: ignore
except ImportError:
    load_broker_config = None

def test_mt5_connection():
    print("=" * 50)
    print("MT5 CONNECTION DIAGNOSTIC TEST")
    print("=" * 50)

    # Load credentials from environment using our config loader
    if load_broker_config:
        config = load_broker_config('config/broker_config.json')
        login = config.get('login')
        password = config.get('password')
        server = config.get('server')
        path = config.get('path', r'C:\Program Files\MetaTrader 5\terminal64.exe')
    else:
        # Fallback to direct environment variables
        login = os.getenv('MT5_LOGIN')
        password = os.getenv('MT5_PASSWORD')
        server = os.getenv('MT5_SERVER')
        path = os.getenv('MT5_PATH', r'C:\Program Files\MetaTrader 5\terminal64.exe')

    print(f"Login: {login}")
    print(f"Server: {server}")
    print(f"Path: {path}")
    print()

    # Test 1: Initialize without path
    print("Test 1: Initialize without path")
    try:
        if mt5.initialize():
            print("[SUCCESS] MT5 initialized successfully (auto-detect)")
            mt5.shutdown()
        else:
            print(f"[ERROR] MT5 initialization failed: {mt5.last_error()}")
    except Exception as e:
        print(f"[ERROR] Exception during initialization: {e}")

    print()

    # Test 2: Initialize with path
    print("Test 2: Initialize with explicit path")
    try:
        if mt5.initialize(path=path):
            print("[SUCCESS] MT5 initialized successfully (explicit path)")
            mt5.shutdown()
        else:
            print(f"[ERROR] MT5 initialization failed: {mt5.last_error()}")
    except Exception as e:
        print(f"[ERROR] Exception during initialization: {e}")

    print()

    # Test 3: Full connection with login (if credentials available)
    if login and password and server:
        print("Test 3: Full connection with login")
        try:
            if mt5.initialize(path=path):
                print("[SUCCESS] MT5 initialized")
                if mt5.login(login=int(login), password=password, server=server):
                    print("[SUCCESS] Login successful")
                    account_info = mt5.account_info()
                    if account_info:
                        print(f"[SUCCESS] Account connected: {account_info.login}")
                    else:
                        print("[ERROR] Could not get account info")
                    mt5.shutdown()
                else:
                    print(f"[ERROR] Login failed: {mt5.last_error()}")
                    mt5.shutdown()
            else:
                print(f"[ERROR] MT5 initialization failed: {mt5.last_error()}")
        except Exception as e:
            print(f"[ERROR] Exception during full connection: {e}")
    else:
        print("Test 3: Skipped - missing credentials")

    print()
    print("=" * 50)
    print("TROUBLESHOOTING TIPS:")
    print("1. Make sure MT5 terminal is running")
    print("2. Try running MT5 as Administrator")
    print("3. Enable automated trading in MT5: Tools -> Options -> Expert Advisors")
    print("4. Check that login credentials are correct")
    print("5. Verify server name is correct")
    print("6. Make sure .env file is in the project root")
    print("=" * 50)

if __name__ == "__main__":
    test_mt5_connection()