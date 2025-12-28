"""
Logging Utilities
Handles logging for the trading bot
"""
import logging
import os
from datetime import datetime
from typing import Optional, Dict


class TradingLogger:
    """Custom logger for trading bot"""
    
    def __init__(self, name: str = "TradingBot", log_dir: str = "logs"):
        self.name = name
        self.log_dir = log_dir
        self.logger = self._setup_logger()
    
    def _setup_logger(self) -> logging.Logger:
        """Setup logger with file and console handlers"""
        logger = logging.getLogger(self.name)
        logger.setLevel(logging.DEBUG)
        
        # Create logs directory if it doesn't exist
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
        
        # File handler
        log_file = os.path.join(
            self.log_dir,
            f"trading_bot_{datetime.now().strftime('%Y%m%d')}.log"
        )
        file_handler = logging.FileHandler(log_file)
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

