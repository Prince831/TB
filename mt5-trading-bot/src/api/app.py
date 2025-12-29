"""
Flask API Server for Trading Bot Dashboard
Provides REST API endpoints for monitoring and managing the bot
"""
from flask import Flask, jsonify, request, render_template
from pathlib import Path
import sys
import subprocess
import platform
import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

# Try to import CORS (optional)
try:
    from flask_cors import CORS  # type: ignore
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
    'timeframe': 'M15',
    'process': None,
    'pid': None
}


def format_date_for_json(date_value):
    """Helper function to convert date/datetime to ISO format string
    
    Handles both datetime objects and strings (from SQLite)
    """
    if not date_value:
        return None
    
    if isinstance(date_value, str):
        # Already a string from SQLite
        return date_value
    elif hasattr(date_value, 'isoformat'):
        # datetime/date object
        return date_value.isoformat()
    else:
        # Fallback: convert to string
        return str(date_value)


@app.route('/')
def index():
    """Serve the main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get bot status"""
    try:
        # Load actual config to get symbol(s) and timeframe
        base_dir = Path(__file__).parent.parent.parent
        config_path = base_dir / 'config' / 'broker_config.json'
        symbol = 'EURUSD'
        symbols = ['EURUSD']
        timeframe = 'M15'
        
        try:
            import json
            if config_path.exists():
                with open(config_path, 'r') as f:
                    broker_config = json.load(f)
                    # Support both single symbol and multiple symbols
                    symbols_config = broker_config.get('symbols', None)
                    if symbols_config and isinstance(symbols_config, list) and len(symbols_config) > 0:
                        symbols = symbols_config
                        symbol = symbols[0]  # Use first for display
                    else:
                        symbol = broker_config.get('symbol', 'EURUSD')
                        symbols = [symbol]
                    timeframe = broker_config.get('timeframe', 'M15')
        except Exception:
            pass  # Use defaults if config can't be read
        
        # Try to check MT5 connection status (without disconnecting immediately)
        mt5_connected = False
        account_info = None
        
        if MT5Connector:
            try:
                sys.path.insert(0, str(base_dir / 'src'))
                from utils.logger import TradingLogger
                logger = TradingLogger("DashboardAPI")
                connector = MT5Connector(str(config_path), logger)
                
                # Check connection without forcing disconnect
                # Only connect if not already connected, and check quickly
                if connector.is_connected() or connector.connect():
                    mt5_connected = True
                    account_info = connector.get_account_info()
                    # Disconnect only after getting info
                    connector.disconnect()
                else:
                    mt5_connected = False
            except Exception as e:
                # MT5 not available or not configured
                mt5_connected = False
        
        # Check if process is still running
        process = bot_status.get('process')
        is_running = bot_status.get('running', False)
        if process:
            if process.poll() is not None:
                # Process has terminated
                is_running = False
                bot_status['running'] = False
                bot_status['process'] = None
                bot_status['pid'] = None
        
        status = {
            'bot_running': is_running,
            'mt5_connected': mt5_connected,
            'symbol': symbol,  # Primary symbol (for backward compatibility)
            'symbols': symbols,  # All symbols being monitored
            'timeframe': timeframe,  # Use actual config value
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
                'entry_time': format_date_for_json(trade.get('entry_time')),
                'exit_time': format_date_for_json(trade.get('exit_time')),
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
    """Get current open positions (from MT5 if available, otherwise from database)"""
    try:
        symbol = request.args.get('symbol', None)
        positions_list = []
        data_source = 'database'  # Track where data came from
        
        # Try to get positions directly from MT5 for accuracy
        if MT5Connector:
            try:
                base_dir = Path(__file__).parent.parent.parent
                config_path = base_dir / 'config' / 'broker_config.json'
                sys.path.insert(0, str(base_dir / 'src'))
                from utils.logger import TradingLogger
                logger = TradingLogger("DashboardAPI")
                connector = MT5Connector(str(config_path), logger)
                
                if connector.is_connected() or connector.connect():
                    # Get positions directly from MT5
                    mt5_positions = connector.get_positions(symbol=symbol)
                    
                    if mt5_positions:
                        # Convert MT5 positions to API format
                        # Note: MT5 connector returns dict with 'type' field (0=BUY, 1=SELL)
                        # Note: Connector's _position_to_dict doesn't include sl/tp/magic,
                        # so we'll use 0 as defaults (same as main.py does)
                        for pos in mt5_positions:
                            # Convert position type: 0 = BUY, 1 = SELL (mt5.POSITION_TYPE_BUY = 0)
                            pos_type = pos.get('type', 0)
                            order_type = 'BUY' if pos_type == 0 else 'SELL'
                            
                            positions_list.append({
                                'ticket': pos.get('ticket'),
                                'symbol': pos.get('symbol'),
                                'order_type': order_type,
                                'volume': pos.get('volume', 0),
                                'entry_price': pos.get('price_open', 0),
                                'current_price': pos.get('price_current', 0),
                                'stop_loss': pos.get('sl', 0),  # Default to 0 if not in connector dict
                                'take_profit': pos.get('tp', 0),  # Default to 0 if not in connector dict
                                'profit': pos.get('profit', 0),
                                'swap': pos.get('swap', 0),
                                'entry_time': format_date_for_json(datetime.fromtimestamp(pos.get('time', 0)) if pos.get('time') else datetime.now()),
                                'comment': pos.get('comment', ''),
                                'magic_number': pos.get('magic', 0)  # Default to 0 if not in connector dict
                            })
                        data_source = 'mt5'
                    connector.disconnect()
            except Exception as e:
                # If MT5 fetch fails, fall back to database
                pass
        
        # Fall back to database if MT5 not available or failed
        if data_source == 'database':
            db_positions = db.get_open_positions(symbol=symbol)
            for pos in db_positions:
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
                    'entry_time': format_date_for_json(pos.get('entry_time')),
                    'comment': pos.get('comment'),
                    'magic_number': pos.get('magic_number')
                })
        
        return jsonify({
            'positions': positions_list,
            'count': len(positions_list),
            'data_source': data_source,  # Indicate source: 'mt5' or 'database'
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
        
        # Get trade statistics (closed trades only)
        stats = db.get_trade_statistics(symbol=symbol)
        
        # Get unrealized profit from open positions
        open_positions = db.get_open_positions(symbol=symbol)
        unrealized_profit = sum(pos.get('profit', 0) or 0 for pos in open_positions)
        unrealized_swap = sum(pos.get('swap', 0) or 0 for pos in open_positions)
        total_unrealized = unrealized_profit + unrealized_swap
        
        # Combine closed trades profit with open positions unrealized profit
        closed_profit = stats.get('total_profit', 0) or 0
        total_profit = closed_profit + total_unrealized
        
        # Ensure stats values are JSON-serializable (handle None, convert floats)
        if stats:
            serializable_stats = {}
            for key, value in stats.items():
                if value is None:
                    serializable_stats[key] = 0 if key in ['total_trades', 'winning_trades', 'losing_trades', 'breakeven_trades'] else None
                elif isinstance(value, (int, float)):
                    # Convert to float to ensure JSON serialization
                    serializable_stats[key] = float(value) if value is not None else None
                else:
                    serializable_stats[key] = value
            stats = serializable_stats
        else:
            stats = {}
        
        # Update total_profit to include unrealized profit from open positions
        stats['total_profit'] = float(total_profit)
        stats['closed_profit'] = float(closed_profit)
        stats['unrealized_profit'] = float(total_unrealized)
        
        # Get daily metrics
        start_date = datetime.now() - timedelta(days=days)
        daily_metrics = db.get_daily_metrics(start_date=start_date)
        
        # Convert daily metrics to JSON-serializable format
        daily_list = []
        for metric in daily_metrics:
            daily_list.append({
                'date': format_date_for_json(metric.get('date')),
                'starting_balance': float(metric.get('starting_balance')) if metric.get('starting_balance') is not None else None,
                'ending_balance': float(metric.get('ending_balance')) if metric.get('ending_balance') is not None else None,
                'total_trades': int(metric.get('total_trades')) if metric.get('total_trades') is not None else 0,
                'winning_trades': int(metric.get('winning_trades')) if metric.get('winning_trades') is not None else 0,
                'losing_trades': int(metric.get('losing_trades')) if metric.get('losing_trades') is not None else 0,
                'total_profit': float(metric.get('total_profit')) if metric.get('total_profit') is not None else None,
                'total_loss': float(metric.get('total_loss')) if metric.get('total_loss') is not None else None,
                'max_drawdown': float(metric.get('max_drawdown')) if metric.get('max_drawdown') is not None else None,
                'max_drawdown_pct': float(metric.get('max_drawdown_pct')) if metric.get('max_drawdown_pct') is not None else None,
                'profit_factor': float(metric.get('profit_factor')) if metric.get('profit_factor') is not None else None,
                'win_rate': float(metric.get('win_rate')) if metric.get('win_rate') is not None else None
            })
        
        return jsonify({
            'statistics': stats,
            'daily_metrics': daily_list,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error in get_performance endpoint: {error_trace}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get bot configuration"""
    try:
        import json
        base_dir = Path(__file__).parent.parent.parent
        trading_rules_path = base_dir / 'config' / 'trading_rules.json'
        broker_config_path = base_dir / 'config' / 'broker_config.json'
        
        # Load trading rules
        config = {}
        if trading_rules_path.exists():
            with open(trading_rules_path, 'r') as f:
                config = json.load(f)
        
        # Load broker config for symbol(s) and timeframe
        symbol = 'EURUSD'
        symbols = ['EURUSD']
        timeframe = 'M15'
        if broker_config_path.exists():
            try:
                with open(broker_config_path, 'r') as f:
                    broker_config = json.load(f)
                    # Support both single symbol and multiple symbols
                    symbols_config = broker_config.get('symbols', None)
                    if symbols_config and isinstance(symbols_config, list) and len(symbols_config) > 0:
                        symbols = symbols_config
                        symbol = symbols[0]  # Use first for display
                    else:
                        symbol = broker_config.get('symbol', 'EURUSD')
                        symbols = [symbol]
                    timeframe = broker_config.get('timeframe', 'M15')
            except Exception:
                pass
        
        # Don't expose sensitive information
        safe_config = {
            'max_risk_per_trade': config.get('max_risk_per_trade'),
            'max_daily_loss': config.get('max_daily_loss'),
            'max_position_size': config.get('max_position_size'),
            'stop_loss_pips': config.get('stop_loss_pips'),
            'take_profit_pips': config.get('take_profit_pips'),
            'max_open_positions': config.get('max_open_positions'),
            'check_interval_seconds': config.get('check_interval_seconds'),
            'symbol': symbol,  # Primary symbol (for backward compatibility)
            'symbols': symbols,  # All symbols being monitored
            'timeframe': timeframe  # Use actual config value
        }
        
        return jsonify(safe_config), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/bot/start', methods=['POST'])
def start_bot():
    """Start the trading bot"""
    try:
        # Check if bot is already running
        if bot_status.get('running', False):
            # Check if process is still alive
            process = bot_status.get('process')
            if process:
                if process.poll() is None:  # Process is still running
                    return jsonify({
                        'success': False,
                        'message': 'Bot is already running',
                        'pid': bot_status.get('pid')
                    }), 400
                else:
                    # Process died, reset status
                    bot_status['running'] = False
                    bot_status['process'] = None
                    bot_status['pid'] = None
        
        # Get base directory
        base_dir = Path(__file__).parent.parent.parent
        main_script = base_dir / 'main.py'
        
        if not main_script.exists():
            return jsonify({
                'success': False,
                'error': 'main.py not found'
            }), 404
        
        # Determine Python command based on platform
        try:
            import shutil
            # Try py launcher first on Windows, then python, then python3
            if platform.system() == 'Windows':
                python_cmd = shutil.which('py') or shutil.which('python') or 'python'
            else:
                python_cmd = shutil.which('python3') or shutil.which('python') or 'python3'
        except:
            python_cmd = 'python' if platform.system() == 'Windows' else 'python3'
        
        # Start the bot process
        try:
            # Start the bot as a subprocess
            # Note: We don't use CREATE_NEW_PROCESS_GROUP because it makes termination harder
            # Regular subprocess termination works fine with signal handlers
            process = subprocess.Popen(
                [python_cmd, str(main_script)],
                cwd=str(base_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            bot_status['process'] = process
            bot_status['pid'] = process.pid
            bot_status['running'] = True
            bot_status['last_update'] = datetime.now().isoformat()
            
            return jsonify({
                'success': True,
                'message': 'Bot started successfully',
                'pid': process.pid,
                'timestamp': datetime.now().isoformat()
            }), 200
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Failed to start bot: {str(e)}'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/bot/stop', methods=['POST'])
def stop_bot():
    """Stop the trading bot"""
    try:
        process = bot_status.get('process')
        
        if not process:
            # Check if there's a PID but no process object
            pid = bot_status.get('pid')
            if pid:
                try:
                    if platform.system() == 'Windows':
                        import signal
                        os.kill(pid, signal.SIGTERM)
                    else:
                        os.kill(pid, 15)  # SIGTERM
                except:
                    pass
            
            bot_status['running'] = False
            bot_status['process'] = None
            bot_status['pid'] = None
            
            return jsonify({
                'success': True,
                'message': 'Bot stopped (process not found)',
                'timestamp': datetime.now().isoformat()
            }), 200
        
        # Check if process is still running
        if process.poll() is None:
            # Process is still running, terminate it gracefully
            try:
                # Send SIGTERM (or equivalent) for graceful shutdown
                # The bot's signal_handler will catch this and shutdown cleanly
                process.terminate()
                # Wait up to 10 seconds for graceful shutdown
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                # Force kill if it doesn't terminate gracefully
                # Note: Process will be force killed, logging happens in bot's cleanup
                process.kill()
                process.wait()
            except Exception as e:
                # Try to kill if terminate fails
                try:
                    process.kill()
                    process.wait()
                except:
                    pass
        
        bot_status['running'] = False
        bot_status['process'] = None
        bot_status['pid'] = None
        bot_status['last_update'] = datetime.now().isoformat()
        
        return jsonify({
            'success': True,
            'message': 'Bot stopped successfully',
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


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

