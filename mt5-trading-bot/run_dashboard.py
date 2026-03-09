#!/usr/bin/env python3
"""
Run the Trading Bot Dashboard
Starts the Flask API server with the web dashboard
"""
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from api.app import app

if __name__ == '__main__':
    print("=" * 60)
    print("MT5 Trading Bot Dashboard")
    print("=" * 60)
    print("\nStarting dashboard server...")
    print("Dashboard URL: http://localhost:5000")
    print("API Base URL: http://localhost:5000/api")
    print("\nAvailable endpoints:")
    print("  GET  /                 - Dashboard homepage")
    print("  GET  /api/status       - Bot status")
    print("  GET  /api/trades       - Trade history")
    print("  GET  /api/positions    - Current positions")
    print("  GET  /api/performance  - Performance metrics")
    print("  GET  /api/config       - Bot configuration")
    print("  GET  /api/health       - Health check")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    debug_enabled = os.getenv('FLASK_DEBUG', '0').lower() in {'1', 'true', 'yes', 'on'}
    app.run(debug=debug_enabled, host='0.0.0.0', port=5000)

