"""
Market Data Handler
Fetches and processes market data from MT5
"""
import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from typing import Optional, Dict
from datetime import datetime, timedelta


class MarketData:
    """Handles market data retrieval and indicator calculations"""
    
    def __init__(self, connector):
        self.connector = connector
        self.timeframe_map = {
            'M1': mt5.TIMEFRAME_M1,
            'M5': mt5.TIMEFRAME_M5,
            'M15': mt5.TIMEFRAME_M15,
            'M30': mt5.TIMEFRAME_M30,
            'H1': mt5.TIMEFRAME_H1,
            'H4': mt5.TIMEFRAME_H4,
            'D1': mt5.TIMEFRAME_D1,
            'W1': mt5.TIMEFRAME_W1,
            'MN1': mt5.TIMEFRAME_MN1
        }
    
    def get_timeframe(self, timeframe_str: str) -> int:
        """Convert timeframe string to MT5 constant"""
        return self.timeframe_map.get(timeframe_str.upper(), mt5.TIMEFRAME_M15)
    
    def get_rates(self, symbol: str, timeframe: str, count: int = 1000, 
                   start_date: Optional[datetime] = None) -> Optional[pd.DataFrame]:
        """Get historical rates (OHLCV)"""
        if not self.connector.is_connected():
            return None
        
        # First check if symbol is available
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            error = mt5.last_error()
            error_msg = f"Symbol '{symbol}' not found in MT5"
            if error[0] == -1:
                error_msg += " (Symbol not available in your broker or not enabled in Market Watch)"
            else:
                error_msg += f". Error: {error}"
            print(f"Failed to get rates for {symbol}. {error_msg}")
            return None
        
        # Enable symbol in Market Watch if needed
        if not symbol_info.visible:
            if not mt5.symbol_select(symbol, True):
                print(f"Warning: Failed to enable symbol '{symbol}' in Market Watch")
        
        tf = self.get_timeframe(timeframe)
        
        if start_date:
            rates = mt5.copy_rates_from(symbol, tf, start_date, count)
        else:
            rates = mt5.copy_rates_from_pos(symbol, tf, 0, count)
        
        if rates is None or len(rates) == 0:
            error = mt5.last_error()
            error_msg = f"Failed to get rates for {symbol}"
            if error[0] == -1:
                error_msg += " (Symbol data not available - check Market Watch)"
            else:
                error_msg += f". Error: {error}"
            print(error_msg)
            return None
        
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        
        return df
    
    def get_current_price(self, symbol: str) -> Optional[Dict]:
        """Get current bid/ask prices"""
        if not self.connector.is_connected():
            return None
        
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            print(f"Failed to get tick for {symbol}. Error: {mt5.last_error()}")
            return None
        
        return {
            'bid': tick.bid,
            'ask': tick.ask,
            'spread': tick.ask - tick.bid,
            'time': datetime.fromtimestamp(tick.time),
            'volume': tick.volume
        }
    
    def calculate_sma(self, df: pd.DataFrame, period: int, column: str = 'close') -> pd.Series:
        """Calculate Simple Moving Average"""
        return df[column].rolling(window=period).mean()
    
    def calculate_ema(self, df: pd.DataFrame, period: int, column: str = 'close') -> pd.Series:
        """Calculate Exponential Moving Average"""
        return df[column].ewm(span=period, adjust=False).mean()
    
    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def calculate_macd(self, df: pd.DataFrame, fast: int = 12, slow: int = 26, 
                       signal: int = 9, column: str = 'close') -> Dict[str, pd.Series]:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        ema_fast = df[column].ewm(span=fast, adjust=False).mean()
        ema_slow = df[column].ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        }
    
    def calculate_bollinger_bands(self, df: pd.DataFrame, period: int = 20, 
                                  std_dev: int = 2, column: str = 'close') -> Dict[str, pd.Series]:
        """Calculate Bollinger Bands"""
        sma = df[column].rolling(window=period).mean()
        std = df[column].rolling(window=period).std()
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        return {
            'upper': upper_band,
            'middle': sma,
            'lower': lower_band
        }
    
    def calculate_atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Average True Range"""
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())

        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)

        return true_range.rolling(window=period).mean()

    def calculate_stochastic(self, df: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> Dict[str, pd.Series]:
        """Calculate Stochastic Oscillator"""
        lowest_low = df['low'].rolling(window=k_period).min()
        highest_high = df['high'].rolling(window=k_period).max()

        k_percent = 100 * ((df['close'] - lowest_low) / (highest_high - lowest_low))
        d_percent = k_percent.rolling(window=d_period).mean()

        return {
            'k': k_percent,
            'd': d_percent
        }

    def calculate_volume_ma(self, df: pd.DataFrame, period: int = 20) -> pd.Series:
        """Calculate Volume Moving Average"""
        return df['tick_volume'].rolling(window=period).mean()
    
    def calculate_indicators(self, df: pd.DataFrame, indicators: Optional[Dict] = None) -> pd.DataFrame:
        """Calculate all technical indicators"""
        if indicators is None:
            # Default indicators
            df['SMA_10'] = self.calculate_sma(df, 10)
            df['SMA_20'] = self.calculate_sma(df, 20)
            df['SMA_21'] = self.calculate_sma(df, 21)
            df['SMA_50'] = self.calculate_sma(df, 50)
            df['EMA_12'] = self.calculate_ema(df, 12)
            df['EMA_26'] = self.calculate_ema(df, 26)
            df['RSI'] = self.calculate_rsi(df['close'], 14)

            macd = self.calculate_macd(df)
            df['MACD'] = macd['macd']
            df['MACD_Signal'] = macd['signal']
            df['MACD_Histogram'] = macd['histogram']

            bb = self.calculate_bollinger_bands(df)
            df['BB_Upper'] = bb['upper']
            df['BB_Middle'] = bb['middle']
            df['BB_Lower'] = bb['lower']

            stoch = self.calculate_stochastic(df)
            df['Stoch_K'] = stoch['k']
            df['Stoch_D'] = stoch['d']

            df['ATR'] = self.calculate_atr(df)
            df['Volume_MA'] = self.calculate_volume_ma(df)
        else:
            # Custom indicators based on config
            if 'SMA' in indicators:
                for period in indicators['SMA']:
                    df[f'SMA_{period}'] = self.calculate_sma(df, period)
            
            if 'EMA' in indicators:
                for period in indicators['EMA']:
                    df[f'EMA_{period}'] = self.calculate_ema(df, period)
            
            if 'RSI' in indicators:
                period = indicators['RSI'].get('period', 14)
                df['RSI'] = self.calculate_rsi(df['close'], period)
            
            if 'MACD' in indicators:
                params = indicators['MACD']
                macd = self.calculate_macd(df, 
                                          fast=params.get('fast', 12),
                                          slow=params.get('slow', 26),
                                          signal=params.get('signal', 9))
                df['MACD'] = macd['macd']
                df['MACD_Signal'] = macd['signal']
                df['MACD_Histogram'] = macd['histogram']
        
        return df
    
    def get_latest_signal(self, df: pd.DataFrame) -> Dict:
        """Get latest trading signals from indicators"""
        if df.empty:
            return {}
        
        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest
        
        signals = {
            'price': latest['close'],
            'sma_20': latest.get('SMA_20', None),
            'sma_50': latest.get('SMA_50', None),
            'rsi': latest.get('RSI', None),
            'macd': latest.get('MACD', None),
            'macd_signal': latest.get('MACD_Signal', None),
            'macd_histogram': latest.get('MACD_Histogram', None),
            'bb_upper': latest.get('BB_Upper', None),
            'bb_lower': latest.get('BB_Lower', None),
            'atr': latest.get('ATR', None)
        }
        
        # Calculate signal strength
        buy_signals = 0
        sell_signals = 0
        
        # MA Crossover
        if signals['sma_20'] and signals['sma_50']:
            if latest['SMA_20'] > latest['SMA_50'] and prev['SMA_20'] <= prev['SMA_50']:
                buy_signals += 1
            elif latest['SMA_20'] < latest['SMA_50'] and prev['SMA_20'] >= prev['SMA_50']:
                sell_signals += 1
        
        # RSI
        if signals['rsi']:
            if latest['RSI'] < 30:
                buy_signals += 1
            elif latest['RSI'] > 70:
                sell_signals += 1
        
        # MACD
        if signals['macd'] and signals['macd_signal']:
            if latest['MACD'] > latest['MACD_Signal'] and prev['MACD'] <= prev['MACD_Signal']:
                buy_signals += 1
            elif latest['MACD'] < latest['MACD_Signal'] and prev['MACD'] >= prev['MACD_Signal']:
                sell_signals += 1
        
        signals['buy_signals'] = buy_signals
        signals['sell_signals'] = sell_signals
        
        return signals

