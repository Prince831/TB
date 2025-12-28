"""
Flask API Server for Trading Bot Dashboard
Provides REST API endpoints for monitoring and managing the bot
"""
from flask import Flask, jsonify, request, render_template
from pathlib import Path
import sys
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

# Try to import CORS (optional)
try:
    from flask_cors import CORS
    CORS_AVAILABLE = True
except ImportError:
    CORS_AVAILABLE = False
    print("Warning: flask-cors not installed. CORS disabled. Install with: pip install flask-cors")

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    from database.trade_db import TradeDatabase
except ImportError:
    # Fallback for direct execution
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from database.trade_db import TradeDatabase

# MT5Connector is optional (dashboard works without MT5 installed)
MT5Connector = None
try:
    from connection.mt5_connector import MT5Connector
except ImportError:
    # MT5 not available, dashboard will work but won't show MT5 status
    pass

# Determine template and static folders
base_dir = Path(__file__).parent.parent.parent
app = Flask(__name__, 
            template_folder=str(base_dir / 'templates'),
            static_folder=str(base_dir / 'static'))

if CORS_AVAILABLE:
    CORS(app)  # Enable CORS for API requests

# Initialize database
db = TradeDatabase()

# Store bot status (in production, use Redis or database)
bot_status = {
    'running': False,
    'last_update': None,
    'symbol': 'EURUSD',
    'timeframe': 'M15'
}


@app.route('/')
def index():
    """Serve the main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get bot status"""
    try:
        # Try to check MT5 connection status
        mt5_connected = False
        account_info = None
        
        if MT5Connector:
            try:
                base_dir = Path(__file__).parent.parent.parent
                config_path = base_dir / 'config' / 'broker_config.json'
                sys.path.insert(0, str(base_dir / 'src'))
                from utils.logger import TradingLogger
                logger = TradingLogger("DashboardAPI")
                connector = MT5Connector(str(config_path), logger)
                mt5_connected = connector.connect()
                
                if mt5_connected:
                    account_info = connector.get_account_info()
                
                if connector:
                    connector.disconnect()
            except Exception as e:
                # MT5 not available or not configured
                pass
        
        status = {
            'bot_running': bot_status.get('running', False),
            'mt5_connected': mt5_connected,
            'symbol': bot_status.get('symbol', 'EURUSD'),
            'timeframe': bot_status.get('timeframe', 'M15'),
            'last_update': bot_status.get('last_update'),
            'account_info': account_info,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(status), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/trades', methods=['GET'])
def get_trades():
    """Get trade history"""
    try:
        symbol = request.args.get('symbol', None)
        limit = request.args.get('limit', type=int)
        start_date = request.args.get('start_date', None)
        end_date = request.args.get('end_date', None)
        
        # Parse dates if provided
        start = None
        end = None
        if start_date:
            start = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        if end_date:
            end = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        
        trades = db.get_trades(
            symbol=symbol,
            start_date=start,
            end_date=end,
            limit=limit
        )
        
        # Convert to JSON-serializable format
        trades_list = []
        for trade in trades:
            trades_list.append({
                'id': trade.get('id'),
                'ticket': trade.get('ticket'),
                'symbol': trade.get('symbol'),
                'order_type': trade.get('order_type'),
                'volume': trade.get('volume'),
                'entry_price': trade.get('entry_price'),
                'exit_price': trade.get('exit_price'),
                'stop_loss': trade.get('stop_loss'),
                'take_profit': trade.get('take_profit'),
                'profit': trade.get('profit'),
                'swap': trade.get('swap'),
                'commission': trade.get('commission'),
                'entry_time': trade.get('entry_time').isoformat() if trade.get('entry_time') else None,
                'exit_time': trade.get('exit_time').isoformat() if trade.get('exit_time') else None,
                'comment': trade.get('comment'),
                'magic_number': trade.get('magic_number')
            })
        
        return jsonify({
            'trades': trades_list,
            'count': len(trades_list),
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/positions', methods=['GET'])
def get_positions():
    """Get current open positions"""
    try:
        symbol = request.args.get('symbol', None)
        positions = db.get_open_positions(symbol=symbol)
        
        # Convert to JSON-serializable format
        positions_list = []
        for pos in positions:
            positions_list.append({
                'id': pos.get('id'),
                'ticket': pos.get('ticket'),
                'symbol': pos.get('symbol'),
                'order_type': pos.get('order_type'),
                'volume': pos.get('volume'),
                'entry_price': pos.get('entry_price'),
                'current_price': pos.get('current_price'),
                'stop_loss': pos.get('stop_loss'),
                'take_profit': pos.get('take_profit'),
                'profit': pos.get('profit'),
                'swap': pos.get('swap'),
                'entry_time': pos.get('entry_time').isoformat() if pos.get('entry_time') else None,
                'comment': pos.get('comment'),
                'magic_number': pos.get('magic_number')
            })
        
        return jsonify({
            'positions': positions_list,
            'count': len(positions_list),
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/performance', methods=['GET'])
def get_performance():
    """Get performance statistics"""
    try:
        symbol = request.args.get('symbol', None)
        days = request.args.get('days', type=int, default=30)
        
        # Get trade statistics
        stats = db.get_trade_statistics(symbol=symbol)
        
        # Get daily metrics
        start_date = datetime.now() - timedelta(days=days)
        daily_metrics = db.get_daily_metrics(start_date=start_date)
        
        # Convert daily metrics to JSON-serializable format
        daily_list = []
        for metric in daily_metrics:
            daily_list.append({
                'date': metric.get('date').isoformat() if metric.get('date') else None,
                'starting_balance': metric.get('starting_balance'),
                'ending_balance': metric.get('ending_balance'),
                'total_trades': metric.get('total_trades'),
                'winning_trades': metric.get('winning_trades'),
                'losing_trades': metric.get('losing_trades'),
                'total_profit': metric.get('total_profit'),
                'total_loss': metric.get('total_loss'),
                'max_drawdown': metric.get('max_drawdown'),
                'max_drawdown_pct': metric.get('max_drawdown_pct'),
                'profit_factor': metric.get('profit_factor'),
                'win_rate': metric.get('win_rate')
            })
        
        return jsonify({
            'statistics': stats,
            'daily_metrics': daily_list,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get bot configuration"""
    try:
        import json
        base_dir = Path(__file__).parent.parent.parent
        config_path = base_dir / 'config' / 'trading_rules.json'
        
        if config_path.exists():
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            # Don't expose sensitive information
            safe_config = {
                'max_risk_per_trade': config.get('max_risk_per_trade'),
                'max_daily_loss': config.get('max_daily_loss'),
                'max_position_size': config.get('max_position_size'),
                'stop_loss_pips': config.get('stop_loss_pips'),
                'take_profit_pips': config.get('take_profit_pips'),
                'max_open_positions': config.get('max_open_positions'),
                'check_interval_seconds': config.get('check_interval_seconds'),
                'symbol': bot_status.get('symbol'),
                'timeframe': bot_status.get('timeframe')
            }
            
            return jsonify(safe_config), 200
        else:
            return jsonify({'error': 'Config file not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    }), 200


if __name__ == '__main__':
    print("Starting Trading Bot Dashboard API Server...")
    print("Dashboard available at: http://localhost:5000")
    print("API endpoints available at: http://localhost:5000/api/*")
    app.run(debug=True, host='0.0.0.0', port=5000)

