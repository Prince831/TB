"""
Flask API Server for Trading Bot Dashboard
Provides REST API endpoints for monitoring and managing the bot
"""
from flask import Flask, jsonify, request, render_template  # type: ignore
from pathlib import Path
import sys
import subprocess
import platform
import os
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Tuple, List

# Try to import CORS (optional)
try:
    from flask_cors import CORS  # type: ignore
    CORS_AVAILABLE = True
except ImportError:
    CORS_AVAILABLE = False
    print("Warning: flask-cors not installed. CORS disabled. Install with: pip install flask-cors")

# Try to import Limiter (optional)
try:
    from flask_limiter import Limiter  # type: ignore
    from flask_limiter.util import get_remote_address  # type: ignore
    LIMITER_AVAILABLE = True
except ImportError:
    LIMITER_AVAILABLE = False
    print("Warning: flask-limiter not installed. Rate limiting disabled. Install with: pip install flask-limiter")

# Optional market sentiment imports
MarketNewsService = None
SentimentAnalyzer = None
try:
    from market_news import MarketNewsService
    from sentiment import SentimentAnalyzer
except ImportError:
    pass

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent))  # src directory

try:
    from database.trade_db import TradeDatabase
    from utils.env_config import load_broker_config as _load_broker_config, get_broker_config_path
except ImportError:
    # Fallback for direct execution
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from database.trade_db import TradeDatabase
    from utils.env_config import load_broker_config as _load_broker_config, get_broker_config_path

try:
    from backtesting.backtrader_engine import run_backtest
    BACKTESTING_AVAILABLE = True
except ImportError:
    run_backtest = None  # type: ignore[assignment]
    BACKTESTING_AVAILABLE = False

# MT5Connector is optional (dashboard works without MT5 installed)
MT5Connector = None
try:
    from connection.mt5_connector import MT5Connector
except ImportError:
    # MT5 not available, dashboard will work but won't show MT5 status
    pass

# Determine template and static folders
BASE_DIR = Path(__file__).parent.parent.parent
app = Flask(__name__, 
            template_folder=str(BASE_DIR / 'templates'),
            static_folder=str(BASE_DIR / 'static'))

if CORS_AVAILABLE:
    CORS(app)  # Enable CORS for API requests

# Initialize rate limiter
limiter = None
if LIMITER_AVAILABLE:
    limiter = Limiter(
        get_remote_address,
        app=app,
        default_limits=["1000 per day", "200 per hour"],
        storage_uri="memory://"
    )

# Initialize database
db = TradeDatabase()

# Initialize persistent MT5 connector (stays connected to avoid IPC issues)
mt5_connector = None

def get_persistent_mt5_connector():
    """Get or create persistent MT5 connector instance"""
    global mt5_connector
    if mt5_connector is None and MT5Connector:
        try:
            sys.path.insert(0, str(BASE_DIR / 'src'))
            from utils.logger import TradingLogger
            logger = TradingLogger("DashboardAPI")
            config_path = get_config_path()
            mt5_connector = MT5Connector(str(config_path), logger)
            # Keep it connected persistently
            if not mt5_connector.connect():
                mt5_connector = None
        except Exception:
            mt5_connector = None
    return mt5_connector

# Simple API key authentication (in production, use proper JWT or OAuth)
API_KEY = os.getenv('TRADING_BOT_API_KEY')
if not API_KEY:
    print("Warning: TRADING_BOT_API_KEY is not set. Protected endpoints are disabled.")


def require_api_key(f):
    """Decorator to require API key authentication"""
    def decorated_function(*args, **kwargs):
        if not API_KEY:
            return jsonify({'error': 'TRADING_BOT_API_KEY is not configured on server'}), 503
        provided_key = request.headers.get('X-API-Key') or request.args.get('api_key')
        if not provided_key or provided_key != API_KEY:
            return jsonify({'error': 'Invalid or missing API key'}), 401
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Store bot status (in production, use Redis or database)
bot_status = {
    'running': False,
    'last_update': None,
    'symbol': 'XAUUSD',
    'timeframe': 'M15',
    'process': None,
    'pid': None
}


# ==================== Helper Functions ====================

def get_config_path() -> Path:
    """Get the broker config path"""
    return get_broker_config_path(BASE_DIR)


def load_broker_config() -> Dict[str, Any]:
    """Load broker configuration from environment variables and file

    Returns:
        Dictionary with broker config
    """
    # Use centralized config loader (imported at top of file)
    return _load_broker_config(str(get_config_path()))


def get_symbols_and_timeframe() -> Tuple[str, list, str]:
    """Get symbols and timeframe from config
    
    Returns:
        Tuple of (primary_symbol, symbols_list, timeframe)
    """
    broker_config = load_broker_config()
    
    symbols_config = broker_config.get('symbols', None)
    if symbols_config and isinstance(symbols_config, list) and len(symbols_config) > 0:
        symbols = symbols_config
        symbol = symbols[0]  # Use first for display
    else:
        symbol = broker_config.get('symbol', 'EURUSD')
        symbols = [symbol]
    
    timeframe = broker_config.get('timeframe', 'M15')
    
    return symbol, symbols, timeframe


def create_mt5_connector() -> Optional[Any]:
    """Create and return an MT5Connector instance if available
    
    Returns:
        MT5Connector instance or None if not available
    """
    if not MT5Connector:
        return None
    
    try:
        sys.path.insert(0, str(BASE_DIR / 'src'))
        from utils.logger import TradingLogger
        logger = TradingLogger("DashboardAPI")
        config_path = get_config_path()
        return MT5Connector(str(config_path), logger)
    except Exception:
        return None


def get_mt5_connection_info() -> Tuple[bool, Optional[Dict[str, Any]]]:
    """Get MT5 connection status and account info"""
    connector = get_persistent_mt5_connector()
    if not connector:
        return False, None
    
    try:
        if connector.is_connected():
            account_info = connector.get_account_info()
            return True, account_info
        else:
            # Try to reconnect if disconnected
            if connector.connect():
                account_info = connector.get_account_info()
                return True, account_info
            return False, None
    except Exception:
        return False, None


def format_date_for_json(date_value) -> Optional[str]:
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


def is_debug_enabled() -> bool:
    """Enable debug only when explicitly requested via environment."""
    return os.getenv('FLASK_DEBUG', '0').lower() in {'1', 'true', 'yes', 'on'}


def convert_mt5_position_to_api_format(pos: Dict[str, Any]) -> Dict[str, Any]:
    """Convert MT5 position dictionary to API format
    
    Args:
        pos: Position dict from MT5 connector
        
    Returns:
        Formatted position dict for API response
    """
    pos_type = pos.get('type', 0)
    order_type = 'BUY' if pos_type == 0 else 'SELL'
    
    return {
        'ticket': pos.get('ticket'),
        'symbol': pos.get('symbol'),
        'order_type': order_type,
        'volume': pos.get('volume', 0),
        'entry_price': pos.get('price_open', 0),
        'current_price': pos.get('price_current', 0),
        'stop_loss': pos.get('sl', 0),
        'take_profit': pos.get('tp', 0),
        'profit': pos.get('profit', 0),
        'swap': pos.get('swap', 0),
        'entry_time': format_date_for_json(
            datetime.fromtimestamp(pos.get('time', 0)) if pos.get('time') else datetime.now()
        ),
        'comment': pos.get('comment', ''),
        'magic_number': pos.get('magic', 0)
    }


def convert_db_position_to_api_format(pos: Dict[str, Any]) -> Dict[str, Any]:
    """Convert database position to API format
    
    Args:
        pos: Position dict from database
        
    Returns:
        Formatted position dict for API response
    """
    return {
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
    }


# ==================== Routes ====================

@app.route('/')
def index():
    """Serve the main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/status', methods=['GET'])
@limiter.limit("30 per minute") if limiter else lambda f: f
def get_status():
    """Get bot status"""
    try:
        symbol, symbols, timeframe = get_symbols_and_timeframe()
        mt5_connected, account_info = get_mt5_connection_info()
        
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
        
        # If bot is running, consider it "connected" (even in demo mode)
        effective_connected = mt5_connected or is_running

        status = {
            'bot_running': is_running,
            'mt5_connected': effective_connected,
            'symbol': symbol,
            'symbols': symbols,
            'timeframe': timeframe,
            'last_update': bot_status.get('last_update'),
            'account_info': account_info,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(status), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/trades', methods=['GET'])
@limiter.limit("20 per minute") if limiter else lambda f: f
def get_trades():
    """Get trade history with pagination"""
    try:
        symbol = request.args.get('symbol', None)
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        start_date = request.args.get('start_date', None)
        end_date = request.args.get('end_date', None)

        # Validate pagination parameters
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 100:
            per_page = 50

        # Parse dates if provided
        start = None
        end = None
        if start_date:
            start = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        if end_date:
            end = datetime.fromisoformat(end_date.replace('Z', '+00:00'))

        # Calculate offset
        offset = (page - 1) * per_page

        # Get total count for pagination
        total_trades = db.get_trades_count(
            symbol=symbol,
            start_date=start,
            end_date=end
        )

        # Get paginated trades
        trades = db.get_trades(
            symbol=symbol,
            start_date=start,
            end_date=end,
            limit=per_page,
            offset=offset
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

        # Calculate pagination info
        total_pages = (total_trades + per_page - 1) // per_page  # Ceiling division

        return jsonify({
            'trades': trades_list,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total_trades': total_trades,
                'total_pages': total_pages,
                'has_next': page < total_pages,
                'has_prev': page > 1
            },
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/positions', methods=['GET'])
@limiter.limit("20 per minute") if limiter else lambda f: f
def get_positions():
    """Get current open positions (from MT5 if available, otherwise from database)"""
    try:
        symbol = request.args.get('symbol', None)
        positions_list = []
        data_source = 'database'
        
        # Try to get positions directly from MT5 for accuracy
        connector = get_persistent_mt5_connector()
        if connector:
            try:
                if connector.is_connected() or connector.connect():
                    mt5_positions = connector.get_positions(symbol=symbol)
                    
                    if mt5_positions:
                        positions_list = [convert_mt5_position_to_api_format(pos) for pos in mt5_positions]
                        data_source = 'mt5'
            except Exception:
                pass  # Fall back to database if MT5 fetch fails
        
        # Fall back to database if MT5 not available or failed
        if data_source == 'database':
            db_positions = db.get_open_positions(symbol=symbol)
            positions_list = [convert_db_position_to_api_format(pos) for pos in db_positions]

        # Pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        if page < 1: page = 1
        if per_page < 1 or per_page > 50: per_page = 10
        start = (page - 1) * per_page
        end = start + per_page
        paginated_positions = positions_list[start:end]

        return jsonify({
            'positions': paginated_positions,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': len(positions_list),
                'total_pages': (len(positions_list) + per_page - 1) // per_page
            },
            'count': len(paginated_positions),
            'data_source': data_source,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/performance', methods=['GET'])
@limiter.limit("60 per minute") if limiter else lambda f: f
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
@limiter.limit("10 per minute") if limiter else lambda f: f
def get_config():
    """Get bot configuration"""
    try:
        trading_rules_path = BASE_DIR / 'config' / 'trading_rules.json'
        
        # Load trading rules
        config = {}
        if trading_rules_path.exists():
            with open(trading_rules_path, 'r') as f:
                config = json.load(f)
        
        symbol, symbols, timeframe = get_symbols_and_timeframe()
        
        # Don't expose sensitive information
        safe_config = {
            'max_risk_per_trade': config.get('max_risk_per_trade'),
            'max_daily_loss': config.get('max_daily_loss'),
            'max_position_size': config.get('max_position_size'),
            'stop_loss_pips': config.get('stop_loss_pips'),
            'take_profit_pips': config.get('take_profit_pips'),
            'max_open_positions': config.get('max_open_positions'),
            'check_interval_seconds': config.get('check_interval_seconds'),
            'symbol': symbol,
            'symbols': symbols,
            'timeframe': timeframe
        }
        
        return jsonify(safe_config), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/bot/start', methods=['POST'])
@limiter.limit("5 per minute") if limiter else lambda f: f
@require_api_key
def start_bot():
    """Start the trading bot"""
    try:
        # Check if bot is already running
        if bot_status.get('running', False):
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
        
        main_script = BASE_DIR / 'main.py'
        
        if not main_script.exists():
            return jsonify({
                'success': False,
                'error': 'main.py not found'
            }), 404
        
        # Determine Python command based on platform
        try:
            import shutil
            if platform.system() == 'Windows':
                python_cmd = shutil.which('py') or shutil.which('python') or 'python'
            else:
                python_cmd = shutil.which('python3') or shutil.which('python') or 'python3'
        except:
            python_cmd = 'python' if platform.system() == 'Windows' else 'python3'
        
        # Start the bot process
        try:
            process = subprocess.Popen(
                [python_cmd, str(main_script)],
                cwd=str(BASE_DIR),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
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
@limiter.limit("5 per minute") if limiter else lambda f: f
@require_api_key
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
                process.terminate()
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            except Exception as e:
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
@limiter.limit("60 per minute") if limiter else lambda f: f
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/api/market-sentiment', methods=['GET'])
@limiter.limit("10 per minute") if limiter else lambda f: f
def get_market_sentiment():
    """Get market sentiment analysis from news"""
    try:
        if not MarketNewsService or not SentimentAnalyzer:  # type: ignore
            return jsonify({'error': 'Market sentiment module not available'}), 503

        broker_config = load_broker_config()
        service = MarketNewsService(broker_config)
        analyzer = SentimentAnalyzer()

        news = service.fetch_all_news()
        analyzed_news = analyzer.analyze_news(news)

        news_dicts = [{
            'title': item.title,
            'description': item.description,
            'url': item.url,
            'source': item.source,
            'published_at': item.published_at.isoformat() if item.published_at else None,
            'sentiment': item.sentiment
        } for item in analyzed_news]

        if hasattr(db, 'save_news'):
            db.save_news(news_dicts)

        summary = analyzer.get_market_sentiment(analyzed_news)
        recent_news = db.get_recent_news(10) if hasattr(db, 'get_recent_news') else news_dicts[:10]

        return jsonify({
            'summary': summary,
            'recent_news': recent_news,
            'timestamp': datetime.now().isoformat()
        }), 200

    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error in market-sentiment endpoint: {error_trace}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/backtest/run', methods=['POST'])
@limiter.limit("10 per hour") if limiter else lambda f: f
@require_api_key
def run_backtest_endpoint():
    """Run a backtest and persist run metrics/trades."""
    if not BACKTESTING_AVAILABLE or run_backtest is None:
        return jsonify({'error': 'Backtesting dependencies are not available'}), 503

    payload = request.get_json(silent=True) or {}
    rules_config = payload.get('rules_config', {})
    if not isinstance(rules_config, dict):
        return jsonify({'error': 'rules_config must be a JSON object'}), 400

    run_id = db.create_backtest_run({
        'strategy_name': payload.get('strategy_name', 'RuleStrategy'),
        'symbol': payload.get('symbol'),
        'timeframe': payload.get('timeframe'),
        'start_date': payload.get('start_date'),
        'end_date': payload.get('end_date'),
        'initial_cash': payload.get('initial_cash', 10000),
        'config': payload,
        'status': 'running',
    })

    try:
        result = run_backtest(payload)
        trades: List[Dict[str, Any]] = result.get('trades', [])
        for trade in trades:
            db.add_backtest_trade(run_id, trade)
        db.complete_backtest_run(run_id, result.get('summary', {}))

        return jsonify({
            'run_id': run_id,
            'status': 'completed',
            'summary': result.get('summary', {}),
            'trades_count': len(trades),
            'timestamp': datetime.now().isoformat(),
        }), 200
    except Exception as exc:
        db.fail_backtest_run(run_id, str(exc))
        return jsonify({'error': str(exc), 'run_id': run_id}), 500


@app.route('/api/backtest/runs', methods=['GET'])
@limiter.limit("30 per minute") if limiter else lambda f: f
def get_backtest_runs_endpoint():
    """Return recent backtest run metadata."""
    limit = request.args.get('limit', 20, type=int)
    offset = request.args.get('offset', 0, type=int)
    runs = db.get_backtest_runs(limit=limit, offset=offset)
    return jsonify({
        'runs': runs,
        'count': len(runs),
        'timestamp': datetime.now().isoformat(),
    }), 200


@app.route('/api/backtest/runs/<int:run_id>', methods=['GET'])
@limiter.limit("30 per minute") if limiter else lambda f: f
def get_backtest_run_endpoint(run_id: int):
    """Return full details for one backtest run."""
    run = db.get_backtest_run(run_id)
    if not run:
        return jsonify({'error': 'Backtest run not found'}), 404
    return jsonify({
        'run': run,
        'timestamp': datetime.now().isoformat(),
    }), 200


if __name__ == '__main__':
    print("Starting Trading Bot Dashboard API Server...")
    print("Dashboard available at: http://localhost:5000")
    print("API endpoints available at: http://localhost:5000/api/*")
    app.run(debug=is_debug_enabled(), host='0.0.0.0', port=5000)
