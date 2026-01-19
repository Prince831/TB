"""
Signal Engine
Generates trading signals for Gold using multiple strategies
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple, List
from datetime import datetime, time
from enum import Enum
from .strategy_selector import TradingStrategy


class SignalType(Enum):
    BUY = "buy"
    SELL = "sell"
    NO_SIGNAL = "no_signal"


class SignalEngine:
    """Generates trading signals using multiple strategies"""

    def __init__(self, market_data_handler):
        self.market_data = market_data_handler
        self.symbol = "XAUUSD"

        # Strategy parameters
        self.liquidity_sweep_lookback = 5  # candles
        self.session_high_low_period = 24  # hours
        self.vwap_period = 50
        self.fair_value_lookback = 20

    def generate_signal(self, strategy: TradingStrategy, current_time: Optional[datetime] = None) -> Tuple[SignalType, Dict]:
        """
        Generate trading signal based on selected strategy
        Returns: (signal_type, signal_data)
        """
        if current_time is None:
            current_time = datetime.now()

        # Get required data
        m15_data = self.market_data.get_rates(self.symbol, 'M15', count=100)
        h1_data = self.market_data.get_rates(self.symbol, 'H1', count=50)

        if m15_data is None or h1_data is None:
            return SignalType.NO_SIGNAL, {"error": "Insufficient market data"}

        # Generate signal based on strategy
        if strategy == TradingStrategy.LIQUIDITY_SWEEP_REVERSAL:
            return self._liquidity_sweep_reversal_signal(m15_data, h1_data, current_time)
        elif strategy == TradingStrategy.TREND_PULLBACK_CONTINUATION:
            return self._trend_pullback_continuation_signal(m15_data, h1_data, current_time)
        elif strategy == TradingStrategy.NEWS_AVOIDANCE:
            return SignalType.NO_SIGNAL, {"reason": "News avoidance active"}
        else:
            return SignalType.NO_SIGNAL, {"reason": "No valid strategy selected"}

    def _liquidity_sweep_reversal_signal(self, m15_data: pd.DataFrame, h1_data: pd.DataFrame,
                                       current_time: datetime) -> Tuple[SignalType, Dict]:
        """
        Strategy A: Liquidity Sweep + Reversal
        Win rate target: 65-75%
        """
        signal_data = {"strategy": "liquidity_sweep_reversal"}

        # Check session timing
        if not self._is_valid_session(current_time, ['london_open', 'ny_open']):
            return SignalType.NO_SIGNAL, {**signal_data, "reason": "Invalid session"}

        # Get session highs/lows
        session_high, session_low = self._get_session_high_low(h1_data, current_time)

        current_price = m15_data['close'].iloc[-1]
        prev_price = m15_data['close'].iloc[-2]

        # Check for liquidity sweep (price touches session extreme)
        tolerance = 0.001  # 0.1% tolerance

        swept_high = abs(current_price - session_high) / session_high < tolerance
        swept_low = abs(current_price - session_low) / session_low < tolerance

        if not (swept_high or swept_low):
            return SignalType.NO_SIGNAL, {**signal_data, "reason": "No liquidity sweep"}

        # Check for rejection (price moves back towards equilibrium)
        equilibrium_price = self._calculate_fair_value(m15_data)

        # Look for rejection candles in last few bars
        rejection_found = False
        direction = None

        if swept_high and current_price < prev_price:
            # Potential sell signal (rejected high)
            if current_price > equilibrium_price:
                rejection_found = True
                direction = "sell"
        elif swept_low and current_price > prev_price:
            # Potential buy signal (rejected low)
            if current_price < equilibrium_price:
                rejection_found = True
                direction = "buy"

        if not rejection_found:
            return SignalType.NO_SIGNAL, {**signal_data, "reason": "No rejection pattern"}

        # Check volume confirmation (if available)
        volume_confirmed = self._check_volume_confirmation(m15_data)

        # Calculate entry, stop, and target
        if direction == "buy":
            entry_price = current_price
            stop_loss = session_low * 0.999  # Slightly below sweep low
            take_profit = equilibrium_price + (equilibrium_price - stop_loss) * 1.5
            signal_type = SignalType.BUY
        else:
            entry_price = current_price
            stop_loss = session_high * 1.001  # Slightly above sweep high
            take_profit = equilibrium_price - (stop_loss - equilibrium_price) * 1.5
            signal_type = SignalType.SELL

        signal_data.update({
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "equilibrium_price": equilibrium_price,
            "volume_confirmed": volume_confirmed,
            "rr_ratio": abs(take_profit - entry_price) / abs(entry_price - stop_loss)
        })

        return signal_type, signal_data

    def _trend_pullback_continuation_signal(self, m15_data: pd.DataFrame, h1_data: pd.DataFrame,
                                          current_time: datetime) -> Tuple[SignalType, Dict]:
        """
        Strategy B: Trend Pullback Continuation
        Win rate: 55-60%, RR: Higher (1:2 to 1:3)
        """
        signal_data = {"strategy": "trend_pullback_continuation"}

        # Identify higher timeframe trend
        trend_direction, trend_strength = self._analyze_trend(h1_data)

        if trend_direction == "none" or trend_strength < 0.6:
            return SignalType.NO_SIGNAL, {**signal_data, "reason": "No strong trend"}

        # Find value area (pullback zone)
        value_area = self._find_value_area(h1_data, trend_direction)

        current_price = m15_data['close'].iloc[-1]

        # Check if price is in value area
        if not self._is_price_in_value_area(current_price, value_area):
            return SignalType.NO_SIGNAL, {**signal_data, "reason": "Price not in value area"}

        # Wait for momentum return signal
        momentum_signal = self._check_momentum_return(m15_data, trend_direction)

        if not momentum_signal:
            return SignalType.NO_SIGNAL, {**signal_data, "reason": "No momentum confirmation"}

        # Calculate entry levels
        if trend_direction == "bullish":
            entry_price = current_price
            stop_loss = value_area['low'] * 0.998
            take_profit = value_area['high'] + (value_area['high'] - stop_loss) * 2.0
            signal_type = SignalType.BUY
        else:
            entry_price = current_price
            stop_loss = value_area['high'] * 1.002
            take_profit = value_area['low'] - (stop_loss - value_area['low']) * 2.0
            signal_type = SignalType.SELL

        signal_data.update({
            "trend_direction": trend_direction,
            "trend_strength": trend_strength,
            "value_area": value_area,
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "rr_ratio": abs(take_profit - entry_price) / abs(entry_price - stop_loss)
        })

        return signal_type, signal_data

    def _is_valid_session(self, current_time: datetime, allowed_sessions: List[str]) -> bool:
        """Check if current time is in allowed trading sessions"""
        current_hour = current_time.hour

        session_windows = {
            'london_open': (7, 10),    # 07:00-10:00 UTC
            'ny_open': (13, 16),       # 13:30-16:30 UTC
            'ny_kill_zone': (19, 22),  # 19:00-22:00 UTC
        }

        for session in allowed_sessions:
            if session in session_windows:
                start, end = session_windows[session]
                if start <= current_hour < end:
                    return True

        return False

    def _get_session_high_low(self, h1_data: pd.DataFrame, current_time: datetime) -> Tuple[float, float]:
        """Get session high/low for current trading day"""
        # For simplicity, use last 24 hours high/low
        recent_data = h1_data.tail(24)

        session_high = recent_data['high'].max()
        session_low = recent_data['low'].min()

        return session_high, session_low

    def _calculate_fair_value(self, data: pd.DataFrame) -> float:
        """Calculate fair value using VWAP and moving averages"""
        # VWAP calculation
        typical_price = (data['high'] + data['low'] + data['close']) / 3
        volume = data.get('tick_volume', pd.Series([1] * len(data)))

        if volume.sum() > 0:
            vwap = (typical_price * volume).cumsum() / volume.cumsum()
            current_vwap = vwap.iloc[-1]
        else:
            current_vwap = data['close'].iloc[-1]

        # Moving average
        ma = data['close'].rolling(window=self.fair_value_lookback).mean()
        current_ma = ma.iloc[-1] if not ma.isna().iloc[-1] else data['close'].iloc[-1]

        # Weighted average of VWAP and MA
        fair_value = (current_vwap * 0.6) + (current_ma * 0.4)

        return fair_value

    def _check_volume_confirmation(self, data: pd.DataFrame) -> bool:
        """Check if volume confirms the price action"""
        if 'tick_volume' not in data.columns:
            return True  # Assume confirmed if no volume data

        recent_volume = data['tick_volume'].tail(5)
        avg_volume = data['tick_volume'].tail(20).mean()

        # Check if recent volume is above average
        return recent_volume.mean() > avg_volume

    def _analyze_trend(self, h1_data: pd.DataFrame) -> Tuple[str, float]:
        """Analyze trend direction and strength"""
        if len(h1_data) < 20:
            return "none", 0.0

        # Moving averages
        ma_fast = h1_data['close'].rolling(window=10).mean()
        ma_slow = h1_data['close'].rolling(window=21).mean()

        # Slope calculation
        fast_slope = self._calculate_slope(ma_fast.tail(5))
        slow_slope = self._calculate_slope(ma_slow.tail(5))

        # Trend strength (0-1)
        slope_strength = min(abs(fast_slope) / 0.001, 1.0)  # Normalize

        # Determine direction
        if fast_slope > 0.0005 and slow_slope > 0.0002:
            return "bullish", slope_strength
        elif fast_slope < -0.0005 and slow_slope < -0.0002:
            return "bearish", slope_strength
        else:
            return "none", 0.0

    def _calculate_slope(self, series: pd.Series) -> float:
        """Calculate slope of a series using linear regression"""
        if len(series) < 3 or series.isna().any():
            return 0.0

        x = np.arange(len(series))
        slope, _ = np.polyfit(x, series.values, 1)
        return slope

    def _find_value_area(self, h1_data: pd.DataFrame, trend_direction: str) -> Dict:
        """Find value area for pullback entries"""
        recent_data = h1_data.tail(20)

        if trend_direction == "bullish":
            # In uptrend, value area is recent swing low to current price area
            swing_low = recent_data['low'].min()
            current_price = recent_data['close'].iloc[-1]
            value_high = current_price * 1.005  # 0.5% above current
            value_low = swing_low * 1.002     # 0.2% above swing low
        else:
            # In downtrend, value area is recent swing high to current price area
            swing_high = recent_data['high'].max()
            current_price = recent_data['close'].iloc[-1]
            value_high = swing_high * 0.998   # 0.2% below swing high
            value_low = current_price * 0.995  # 0.5% below current

        return {
            "high": value_high,
            "low": value_low,
            "mid": (value_high + value_low) / 2
        }

    def _is_price_in_value_area(self, price: float, value_area: Dict) -> bool:
        """Check if price is within value area"""
        return value_area['low'] <= price <= value_area['high']

    def _check_momentum_return(self, m15_data: pd.DataFrame, trend_direction: str) -> bool:
        """Check for momentum return signal"""
        recent_data = m15_data.tail(5)

        if len(recent_data) < 3:
            return False

        # Check for increasing momentum in trend direction
        closes = recent_data['close'].values

        if trend_direction == "bullish":
            # Look for higher highs and higher lows in recent candles
            highs = recent_data['high'].values
            lows = recent_data['low'].values

            higher_highs = sum(1 for i in range(1, len(highs)) if highs[i] > highs[i-1])
            higher_lows = sum(1 for i in range(1, len(lows)) if lows[i] > lows[i-1])

            return higher_highs >= 2 and higher_lows >= 2
        else:
            # Look for lower highs and lower lows
            highs = recent_data['high'].values
            lows = recent_data['low'].values

            lower_highs = sum(1 for i in range(1, len(highs)) if highs[i] < highs[i-1])
            lower_lows = sum(1 for i in range(1, len(lows)) if lows[i] < lows[i-1])

            return lower_highs >= 2 and lower_lows >= 2