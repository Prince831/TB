"""
Logging Utilities
Handles logging for the trading bot
"""
import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime
from typing import Optional, Dict
from pathlib import Path


class TradingLogger:
    """Custom logger for trading bot with rotation and duplicate prevention"""
    
    # Track which loggers have been set up to prevent duplicate handlers
    _setup_loggers: set = set()
    
    def __init__(self, name: str = "TradingBot", log_dir: str = "logs", 
                 max_bytes: int = 10 * 1024 * 1024, backup_count: int = 5):
        self.name = name
        self.log_dir = Path(log_dir)
        self.max_bytes = max_bytes
        self.backup_count = backup_count
        self.logger = self._setup_logger()
    
    def _setup_logger(self) -> logging.Logger:
        """Setup logger with file and console handlers (prevents duplicates)"""
        logger = logging.getLogger(self.name)
        
        # Only setup handlers if logger hasn't been configured yet
        if self.name not in TradingLogger._setup_loggers:
            logger.setLevel(logging.DEBUG)
            # Prevent propagation to root logger to avoid duplicate messages
            logger.propagate = False
            
            # Create logs directory if it doesn't exist
            self.log_dir.mkdir(parents=True, exist_ok=True)
            
            # Rotating file handler (prevents log files from growing indefinitely)
            log_file = self.log_dir / f"trading_bot_{datetime.now().strftime('%Y%m%d')}.log"
            try:
                file_handler = RotatingFileHandler(
                    str(log_file),
                    maxBytes=self.max_bytes,
                    backupCount=self.backup_count,
                    encoding='utf-8'
                )
                file_handler.setLevel(logging.DEBUG)
                
                # Console handler
                console_handler = logging.StreamHandler()
                console_handler.setLevel(logging.INFO)
                
                # Formatter
                formatter = logging.Formatter(
                    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S'
                )
                file_handler.setFormatter(formatter)
                console_handler.setFormatter(formatter)
                
                logger.addHandler(file_handler)
                logger.addHandler(console_handler)
                
                TradingLogger._setup_loggers.add(self.name)
            except (OSError, IOError) as e:
                # If file logging fails, at least setup console handler
                console_handler = logging.StreamHandler()
                console_handler.setLevel(logging.WARNING)
                formatter = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S'
                )
                console_handler.setFormatter(formatter)
                logger.addHandler(console_handler)
                logger.warning(f"Failed to setup file logging: {e}. Using console only.")
                TradingLogger._setup_loggers.add(self.name)
        
        return logger
    
    def info(self, message: str):
        """Log info message"""
        self.logger.info(message)
    
    def debug(self, message: str):
        """Log debug message"""
        self.logger.debug(message)
    
    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message"""
        self.logger.error(message)
    
    def critical(self, message: str):
        """Log critical message"""
        self.logger.critical(message)
    
    def log_trade(self, trade_type: str, symbol: str, volume: float, 
                 price: float, sl: Optional[float] = None, 
                 tp: Optional[float] = None, result: Optional[Dict] = None):
        """Log trade execution"""
        message = f"TRADE: {trade_type} | Symbol: {symbol} | Volume: {volume} | Price: {price}"
        if sl:
            message += f" | SL: {sl}"
        if tp:
            message += f" | TP: {tp}"
        if result:
            message += f" | Result: {result.get('success', False)}"
        self.logger.info(message)

