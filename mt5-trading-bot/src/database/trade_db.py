"""
Trade Database Module
Handles database operations for trade history and performance tracking
"""
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import json

try:
    # Try relative import first (when used as module)
    from ..utils.env_config import get_database_path
except ImportError:
    # Fallback to absolute import (when run as script)
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from utils.env_config import get_database_path


class TradeDatabase:
    """Manages trade history and performance data in SQLite database"""
    
    def __init__(self, db_path: Optional[Path] = None):
        """Initialize database connection
        
        Args:
            db_path: Path to database file. If None, uses default from environment/config.
        """
        if db_path is None:
            db_path = get_database_path()
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        self._initialize_tables()
    
    def _initialize_tables(self):
        """Create database tables if they don't exist"""
        cursor = self.conn.cursor()
        
        # Trades table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket INTEGER UNIQUE,
                symbol TEXT NOT NULL,
                order_type TEXT NOT NULL,
                volume REAL NOT NULL,
                entry_price REAL NOT NULL,
                exit_price REAL,
                stop_loss REAL,
                take_profit REAL,
                profit REAL DEFAULT 0,
                swap REAL DEFAULT 0,
                commission REAL DEFAULT 0,
                entry_time TIMESTAMP NOT NULL,
                exit_time TIMESTAMP,
                comment TEXT,
                magic_number INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Performance metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL UNIQUE,
                starting_balance REAL NOT NULL,
                ending_balance REAL NOT NULL,
                total_trades INTEGER DEFAULT 0,
                winning_trades INTEGER DEFAULT 0,
                losing_trades INTEGER DEFAULT 0,
                total_profit REAL DEFAULT 0,
                total_loss REAL DEFAULT 0,
                max_drawdown REAL DEFAULT 0,
                max_drawdown_pct REAL DEFAULT 0,
                profit_factor REAL,
                win_rate REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Positions table (current open positions)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket INTEGER UNIQUE NOT NULL,
                symbol TEXT NOT NULL,
                order_type TEXT NOT NULL,
                volume REAL NOT NULL,
                entry_price REAL NOT NULL,
                current_price REAL,
                stop_loss REAL,
                take_profit REAL,
                profit REAL DEFAULT 0,
                swap REAL DEFAULT 0,
                entry_time TIMESTAMP NOT NULL,
                comment TEXT,
                magic_number INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # News table (for market sentiment endpoint)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS news (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                url TEXT UNIQUE,
                source TEXT,
                published_at TIMESTAMP,
                sentiment TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Backtest runs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS backtest_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                strategy_name TEXT NOT NULL,
                symbol TEXT,
                timeframe TEXT,
                start_date TEXT,
                end_date TEXT,
                initial_cash REAL DEFAULT 10000,
                final_value REAL,
                total_return_pct REAL,
                total_trades INTEGER DEFAULT 0,
                winning_trades INTEGER DEFAULT 0,
                losing_trades INTEGER DEFAULT 0,
                win_rate REAL DEFAULT 0,
                max_drawdown_pct REAL DEFAULT 0,
                sharpe_ratio REAL DEFAULT 0,
                status TEXT DEFAULT 'running',
                error_message TEXT,
                config_json TEXT,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            )
        """)

        # Backtest trades table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS backtest_trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                side TEXT,
                size REAL,
                price REAL,
                pnl REAL,
                pnl_pct REAL,
                entry_time TEXT,
                exit_time TEXT,
                note TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(run_id) REFERENCES backtest_runs(id) ON DELETE CASCADE
            )
        """)
        
        # Create indexes for better query performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_trades_entry_time ON trades(entry_time)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_trades_ticket ON trades(ticket)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_performance_date ON performance_metrics(date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_positions_ticket ON positions(ticket)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_positions_symbol ON positions(symbol)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_news_published_at ON news(published_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_backtest_runs_started_at ON backtest_runs(started_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_backtest_trades_run_id ON backtest_trades(run_id)")
        
        self.conn.commit()
    
    def add_trade(self, trade_data: Dict[str, Any]) -> int:
        """Add a new trade to the database
        
        Args:
            trade_data: Dictionary containing trade information
            
        Returns:
            Database ID of inserted trade
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO trades (
                ticket, symbol, order_type, volume, entry_price, exit_price,
                stop_loss, take_profit, profit, swap, commission,
                entry_time, exit_time, comment, magic_number
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            trade_data.get('ticket'),
            trade_data.get('symbol'),
            trade_data.get('order_type', 'BUY'),
            trade_data.get('volume', 0),
            trade_data.get('entry_price', 0),
            trade_data.get('exit_price'),
            trade_data.get('stop_loss'),
            trade_data.get('take_profit'),
            trade_data.get('profit', 0),
            trade_data.get('swap', 0),
            trade_data.get('commission', 0),
            trade_data.get('entry_time', datetime.now()),
            trade_data.get('exit_time'),
            trade_data.get('comment', ''),
            trade_data.get('magic_number')
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def update_trade_exit(self, ticket: int, exit_price: float, 
                         profit: float, exit_time: Optional[datetime] = None) -> bool:
        """Update trade when position is closed
        
        Args:
            ticket: Trade ticket number
            exit_price: Exit price
            profit: Final profit/loss
            exit_time: Exit time (defaults to now)
            
        Returns:
            True if update successful, False otherwise
        """
        if exit_time is None:
            exit_time = datetime.now()
        
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE trades 
            SET exit_price = ?, profit = ?, exit_time = ?, updated_at = CURRENT_TIMESTAMP
            WHERE ticket = ?
        """, (exit_price, profit, exit_time, ticket))
        
        self.conn.commit()
        return cursor.rowcount > 0
    
    def get_trades(self, symbol: Optional[str] = None,
                   start_date: Optional[datetime] = None,
                   end_date: Optional[datetime] = None,
                   limit: Optional[int] = None,
                   offset: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get trades from database

        Args:
            symbol: Filter by symbol (optional)
            start_date: Filter trades after this date (optional)
            end_date: Filter trades before this date (optional)
            limit: Maximum number of trades to return (optional)
            offset: Number of trades to skip (optional)

        Returns:
            List of trade dictionaries
        """
        cursor = self.conn.cursor()
        query = "SELECT * FROM trades WHERE 1=1"
        params = []

        if symbol:
            query += " AND symbol = ?"
            params.append(symbol)

        if start_date:
            query += " AND entry_time >= ?"
            params.append(start_date)

        if end_date:
            query += " AND entry_time <= ?"
            params.append(end_date)

        query += " ORDER BY entry_time DESC"

        if limit:
            query += " LIMIT ?"
            params.append(limit)

        if offset:
            query += " OFFSET ?"
            params.append(offset)

        cursor.execute(query, params)
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    def get_trades_count(self, symbol: Optional[str] = None,
                        start_date: Optional[datetime] = None,
                        end_date: Optional[datetime] = None) -> int:
        """Get total count of trades matching filters

        Args:
            symbol: Filter by symbol (optional)
            start_date: Filter trades after this date (optional)
            end_date: Filter trades before this date (optional)

        Returns:
            Total number of trades
        """
        cursor = self.conn.cursor()
        query = "SELECT COUNT(*) as count FROM trades WHERE 1=1"
        params = []

        if symbol:
            query += " AND symbol = ?"
            params.append(symbol)

        if start_date:
            query += " AND entry_time >= ?"
            params.append(start_date)

        if end_date:
            query += " AND entry_time <= ?"
            params.append(end_date)

        cursor.execute(query, params)
        row = cursor.fetchone()
        return row['count'] if row else 0
    
    def get_trade_statistics(self, symbol: Optional[str] = None,
                            start_date: Optional[datetime] = None,
                            end_date: Optional[datetime] = None) -> Dict[str, Any]:
        """Get trade statistics
        
        Args:
            symbol: Filter by symbol (optional)
            start_date: Filter trades after this date (optional)
            end_date: Filter trades before this date (optional)
            
        Returns:
            Dictionary with statistics
        """
        cursor = self.conn.cursor()
        
        # Build WHERE clause
        where_clause = "WHERE 1=1"
        params = []
        
        if symbol:
            where_clause += " AND symbol = ?"
            params.append(symbol)
        
        if start_date:
            where_clause += " AND entry_time >= ?"
            params.append(start_date)
        
        if end_date:
            where_clause += " AND entry_time <= ?"
            params.append(end_date)
        
        # Get statistics
        cursor.execute(f"""
            SELECT 
                COUNT(*) as total_trades,
                SUM(CASE WHEN profit > 0 THEN 1 ELSE 0 END) as winning_trades,
                SUM(CASE WHEN profit < 0 THEN 1 ELSE 0 END) as losing_trades,
                SUM(CASE WHEN profit = 0 THEN 1 ELSE 0 END) as breakeven_trades,
                SUM(profit) as total_profit,
                SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END) as total_wins,
                SUM(CASE WHEN profit < 0 THEN ABS(profit) ELSE 0 END) as total_losses,
                AVG(CASE WHEN profit > 0 THEN profit ELSE NULL END) as avg_win,
                AVG(CASE WHEN profit < 0 THEN profit ELSE NULL END) as avg_loss,
                MAX(profit) as max_win,
                MIN(profit) as max_loss,
                SUM(volume) as total_volume
            FROM trades
            {where_clause}
            AND exit_time IS NOT NULL
        """, params)
        
        row = cursor.fetchone()
        
        if not row or row['total_trades'] == 0:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'breakeven_trades': 0,
                'win_rate': 0,
                'total_profit': 0,
                'total_wins': 0,
                'total_losses': 0,
                'total_loss': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'max_win': 0,
                'max_loss': 0,
                'profit_factor': 0,
                'total_volume': 0
            }
        
        total_trades = row['total_trades'] or 0
        winning_trades = row['winning_trades'] or 0
        total_profit = row['total_profit'] or 0
        total_wins = row['total_wins'] or 0
        total_losses = row['total_losses'] or 0
        total_loss = total_losses  # Alias for consistency
        avg_win = row['avg_win'] or 0
        avg_loss = abs(row['avg_loss'] or 0)
        
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        # Use standard profit factor formula: total_wins / total_losses
        profit_factor = (total_wins / total_losses) if total_losses > 0 else 0
        
        return {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': row['losing_trades'] or 0,
            'breakeven_trades': row['breakeven_trades'] or 0,
            'win_rate': round(win_rate, 2),
            'total_profit': round(total_profit, 2),
            'total_wins': round(total_wins, 2),
            'total_losses': round(total_losses, 2),
            'total_loss': round(total_loss, 2),  # Alias for backward compatibility
            'avg_win': round(avg_win, 2),
            'avg_loss': round(-row['avg_loss'], 2) if row['avg_loss'] else 0,
            'max_win': round(row['max_win'] or 0, 2),
            'max_loss': round(row['max_loss'] or 0, 2),
            'profit_factor': round(profit_factor, 2),
            'total_volume': round(row['total_volume'] or 0, 2)
        }
    
    def update_position(self, position_data: Dict[str, Any]) -> bool:
        """Update or insert position (for open positions tracking)
        
        Args:
            position_data: Dictionary containing position information
            
        Returns:
            True if successful
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO positions (
                ticket, symbol, order_type, volume, entry_price, current_price,
                stop_loss, take_profit, profit, swap, entry_time, comment, magic_number
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            position_data.get('ticket'),
            position_data.get('symbol'),
            position_data.get('order_type', 'BUY'),
            position_data.get('volume', 0),
            position_data.get('entry_price', 0),
            position_data.get('current_price'),
            position_data.get('stop_loss'),
            position_data.get('take_profit'),
            position_data.get('profit', 0),
            position_data.get('swap', 0),
            position_data.get('entry_time', datetime.now()),
            position_data.get('comment', ''),
            position_data.get('magic_number')
        ))
        self.conn.commit()
        return True
    
    def delete_position(self, ticket: int) -> bool:
        """Delete position when closed
        
        Args:
            ticket: Position ticket number
            
        Returns:
            True if deleted
        """
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM positions WHERE ticket = ?", (ticket,))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def get_open_positions(self, symbol: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all open positions
        
        Args:
            symbol: Filter by symbol (optional)
            
        Returns:
            List of position dictionaries
        """
        cursor = self.conn.cursor()
        
        if symbol:
            cursor.execute("SELECT * FROM positions WHERE symbol = ?", (symbol,))
        else:
            cursor.execute("SELECT * FROM positions")
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def update_daily_metrics(self, date: datetime, starting_balance: float,
                            ending_balance: float, metrics: Dict[str, Any]) -> bool:
        """Update daily performance metrics
        
        Args:
            date: Date for the metrics
            starting_balance: Starting balance for the day
            ending_balance: Ending balance for the day
            metrics: Dictionary with additional metrics
            
        Returns:
            True if successful
        """
        cursor = self.conn.cursor()
        date_str = date.strftime('%Y-%m-%d')
        
        cursor.execute("""
            INSERT OR REPLACE INTO performance_metrics (
                date, starting_balance, ending_balance, total_trades,
                winning_trades, losing_trades, total_profit, total_loss,
                max_drawdown, max_drawdown_pct, profit_factor, win_rate,
                updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            date_str,
            starting_balance,
            ending_balance,
            metrics.get('total_trades', 0),
            metrics.get('winning_trades', 0),
            metrics.get('losing_trades', 0),
            metrics.get('total_profit', 0),
            metrics.get('total_loss', 0),
            metrics.get('max_drawdown', 0),
            metrics.get('max_drawdown_pct', 0),
            metrics.get('profit_factor', 0),
            metrics.get('win_rate', 0)
        ))
        
        self.conn.commit()
        return True
    
    def get_daily_metrics(self, start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Get daily performance metrics
        
        Args:
            start_date: Start date (optional)
            end_date: End date (optional)
            
        Returns:
            List of daily metrics dictionaries
        """
        cursor = self.conn.cursor()
        query = "SELECT * FROM performance_metrics WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND date >= ?"
            params.append(start_date.strftime('%Y-%m-%d'))
        
        if end_date:
            query += " AND date <= ?"
            params.append(end_date.strftime('%Y-%m-%d'))
        
        query += " ORDER BY date DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def save_news(self, news_items: List[Dict[str, Any]]) -> int:
        """Save analyzed news items.

        Returns:
            Number of inserted/updated records
        """
        if not news_items:
            return 0

        cursor = self.conn.cursor()
        inserted = 0

        for item in news_items:
            cursor.execute(
                """
                INSERT OR REPLACE INTO news (
                    title, description, url, source, published_at, sentiment
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    item.get('title', ''),
                    item.get('description'),
                    item.get('url'),
                    item.get('source'),
                    item.get('published_at'),
                    item.get('sentiment'),
                ),
            )
            inserted += 1

        self.conn.commit()
        return inserted

    def get_recent_news(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent news items ordered by published date."""
        cursor = self.conn.cursor()
        safe_limit = max(1, min(limit, 100))
        cursor.execute(
            """
            SELECT id, title, description, url, source, published_at, sentiment, created_at
            FROM news
            ORDER BY COALESCE(published_at, created_at) DESC
            LIMIT ?
            """,
            (safe_limit,),
        )
        return [dict(row) for row in cursor.fetchall()]

    def create_backtest_run(self, run_data: Dict[str, Any]) -> int:
        """Create a new backtest run and return its ID."""
        config = run_data.get('config', {})
        try:
            config_json = json.dumps(config)
        except (TypeError, ValueError):
            config_json = json.dumps({'raw_config': str(config)})

        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO backtest_runs (
                strategy_name, symbol, timeframe, start_date, end_date,
                initial_cash, status, config_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_data.get('strategy_name', 'RuleStrategy'),
                run_data.get('symbol'),
                run_data.get('timeframe'),
                run_data.get('start_date'),
                run_data.get('end_date'),
                run_data.get('initial_cash', 10000),
                run_data.get('status', 'running'),
                config_json,
            ),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def complete_backtest_run(self, run_id: int, summary: Dict[str, Any]) -> bool:
        """Mark a backtest run as completed and store summary metrics."""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            UPDATE backtest_runs
            SET
                final_value = ?,
                total_return_pct = ?,
                total_trades = ?,
                winning_trades = ?,
                losing_trades = ?,
                win_rate = ?,
                max_drawdown_pct = ?,
                sharpe_ratio = ?,
                status = 'completed',
                completed_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                summary.get('final_value'),
                summary.get('total_return_pct'),
                summary.get('total_trades', 0),
                summary.get('winning_trades', 0),
                summary.get('losing_trades', 0),
                summary.get('win_rate', 0),
                summary.get('max_drawdown_pct', 0),
                summary.get('sharpe_ratio', 0),
                run_id,
            ),
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def fail_backtest_run(self, run_id: int, error_message: str) -> bool:
        """Mark a backtest run as failed."""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            UPDATE backtest_runs
            SET status = 'failed', error_message = ?, completed_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (error_message[:1000], run_id),
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def add_backtest_trade(self, run_id: int, trade: Dict[str, Any]) -> int:
        """Store a backtest trade record."""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO backtest_trades (
                run_id, side, size, price, pnl, pnl_pct, entry_time, exit_time, note
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                trade.get('side'),
                trade.get('size'),
                trade.get('price'),
                trade.get('pnl'),
                trade.get('pnl_pct'),
                trade.get('entry_time'),
                trade.get('exit_time'),
                trade.get('note'),
            ),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def get_backtest_runs(self, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
        """List backtest runs (newest first)."""
        cursor = self.conn.cursor()
        safe_limit = max(1, min(limit, 200))
        safe_offset = max(0, offset)
        cursor.execute(
            """
            SELECT *
            FROM backtest_runs
            ORDER BY started_at DESC, id DESC
            LIMIT ? OFFSET ?
            """,
            (safe_limit, safe_offset),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_backtest_run(self, run_id: int) -> Optional[Dict[str, Any]]:
        """Get one backtest run with associated trades."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM backtest_runs WHERE id = ?", (run_id,))
        run = cursor.fetchone()
        if not run:
            return None

        run_dict = dict(run)
        if run_dict.get('config_json'):
            try:
                run_dict['config'] = json.loads(run_dict['config_json'])
            except (TypeError, ValueError):
                run_dict['config'] = {'raw_config': run_dict['config_json']}
        cursor.execute(
            """
            SELECT * FROM backtest_trades
            WHERE run_id = ?
            ORDER BY COALESCE(exit_time, entry_time) ASC, id ASC
            """,
            (run_id,),
        )
        run_dict['trades'] = [dict(row) for row in cursor.fetchall()]
        return run_dict
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

