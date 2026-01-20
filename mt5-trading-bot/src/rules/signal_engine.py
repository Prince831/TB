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

    def __init__(self, market_data_handler, sentiment_analyzer=None):
        self.market_data = market_data_handler
        self.sentiment_analyzer = sentiment_analyzer
        self.symbol = "XAUUSD"

        # Enhanced strategy parameters
        self.liquidity_sweep_lookback = 5  # candles
        self.session_high_low_period = 24  # hours
        self.vwap_period = 50
        self.fair_value_lookback = 20

        # New confirmation parameters
        self.min_volume_confirmation = 1.2  # Volume must be 20% above average
        self.rsi_confirmation_threshold = 5  # RSI divergence threshold
        self.momentum_confirmation_threshold = 0.001  # Momentum threshold
        self.structure_confirmation_bars = 3  # Bars for structure confirmation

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

        # Enhanced confirmation checks
        confirmations = self._get_signal_confirmations(m15_data, h1_data, swept_high, swept_low)

        # Add sentiment confirmation
        if self.sentiment_analyzer:
            sentiment_data = self.sentiment_analyzer.get_market_sentiment()
            confirmations["sentiment"] = sentiment_data.get("overall_score", 0.0)
            confirmations["sentiment_confirmed"] = self._check_sentiment_confirmation(sentiment_data, swept_high, swept_low)
        else:
            confirmations["sentiment"] = 0.0
            confirmations["sentiment_confirmed"] = True  # Neutral if no sentiment data

        # Check for rejection (price moves back towards equilibrium)
        equilibrium_price = self._calculate_fair_value(m15_data)

        # Look for rejection candles with enhanced criteria
        rejection_analysis = self._analyze_rejection_pattern(m15_data, swept_high, swept_low, equilibrium_price)

        if not rejection_analysis["valid"]:
            return SignalType.NO_SIGNAL, {**signal_data, "reason": rejection_analysis["reason"]}

        direction = rejection_analysis["direction"]

        # Multi-factor confirmation
        if not self._confirm_signal(direction, confirmations, rejection_analysis):
            return SignalType.NO_SIGNAL, {**signal_data, "reason": "Signal confirmation failed"}

        # Calculate optimal entry, stop, and target with enhanced logic
        entry_setup = self._calculate_entry_setup(direction, current_price, session_high, session_low, equilibrium_price, confirmations)

        signal_data.update({
            "entry_price": entry_setup["entry_price"],
            "stop_loss": entry_setup["stop_loss"],
            "take_profit": entry_setup["take_profit"],
            "equilibrium_price": equilibrium_price,
            "confirmations": confirmations,
            "rejection_strength": rejection_analysis["strength"],
            "rr_ratio": entry_setup["rr_ratio"],
            "signal_quality": self._calculate_signal_quality(confirmations, rejection_analysis)
        })

        signal_type = SignalType.BUY if direction == "buy" else SignalType.SELL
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

    def _get_signal_confirmations(self, m15_data: pd.DataFrame, h1_data: pd.DataFrame,
                                swept_high: bool, swept_low: bool) -> Dict:
        """Get comprehensive signal confirmations"""
        confirmations = {
            "volume": False,
            "rsi_divergence": False,
            "momentum": False,
            "structure": False,
            "support_resistance": False,
            "sentiment": 0.0,
            "sentiment_confirmed": True,
            "score": 0
        }

        # Volume confirmation
        confirmations["volume"] = self._check_volume_confirmation_enhanced(m15_data)

        # RSI divergence
        confirmations["rsi_divergence"] = self._check_rsi_divergence(m15_data, swept_high, swept_low)

        # Momentum confirmation
        confirmations["momentum"] = self._check_momentum_confirmation(m15_data)

        # Market structure confirmation
        confirmations["structure"] = self._check_structure_confirmation(h1_data)

        # Support/resistance confirmation
        confirmations["support_resistance"] = self._check_support_resistance(m15_data)

        # Calculate confirmation score
        base_score = sum([
            confirmations["volume"],
            confirmations["rsi_divergence"],
            confirmations["momentum"],
            confirmations["structure"],
            confirmations["support_resistance"]
        ])

        # Add sentiment to score (weighted)
        sentiment_weight = 0.5 if confirmations["sentiment_confirmed"] else -0.5
        confirmations["score"] = base_score + sentiment_weight

        return confirmations

    def _analyze_rejection_pattern(self, data: pd.DataFrame, swept_high: bool, swept_low: bool,
                                 equilibrium_price: float) -> Dict:
        """Enhanced rejection pattern analysis"""
        if len(data) < 3:
            return {"valid": False, "reason": "Insufficient data", "direction": None, "strength": 0}

        current_price = data['close'].iloc[-1]
        prev_price = data['close'].iloc[-2]
        prev_prev_price = data['close'].iloc[-3] if len(data) > 2 else prev_price

        # Check for strong rejection candles
        body_size = abs(data['close'].iloc[-1] - data['open'].iloc[-1])
        wick_size = abs(data['high'].iloc[-1] - data['low'].iloc[-1])
        avg_body = data['close'].rolling(10).apply(lambda x: abs(x - data.loc[x.index, 'open']).mean()).iloc[-1]

        # Rejection strength based on candle characteristics
        strength = 0

        if swept_high and current_price < prev_price:
            # Potential sell signal
            if current_price > equilibrium_price and body_size > avg_body:
                # Check for upper wick rejection
                upper_wick = data['high'].iloc[-1] - max(data['open'].iloc[-1], data['close'].iloc[-1])
                if upper_wick > body_size * 0.7:  # Strong upper wick
                    strength = min(upper_wick / body_size, 3)  # Cap at 3
                    return {
                        "valid": True,
                        "direction": "sell",
                        "strength": strength,
                        "reason": "Valid rejection pattern"
                    }

        elif swept_low and current_price > prev_price:
            # Potential buy signal
            if current_price < equilibrium_price and body_size > avg_body:
                # Check for lower wick rejection
                lower_wick = min(data['open'].iloc[-1], data['close'].iloc[-1]) - data['low'].iloc[-1]
                if lower_wick > body_size * 0.7:  # Strong lower wick
                    strength = min(lower_wick / body_size, 3)  # Cap at 3
                    return {
                        "valid": True,
                        "direction": "buy",
                        "strength": strength,
                        "reason": "Valid rejection pattern"
                    }

        return {"valid": False, "reason": "No strong rejection pattern", "direction": None, "strength": 0}

    def _check_volume_confirmation_enhanced(self, data: pd.DataFrame) -> bool:
        """Enhanced volume confirmation check"""
        if 'tick_volume' not in data.columns:
            return True  # Assume confirmed if no volume data

        recent_volume = data['tick_volume'].tail(3).mean()
        avg_volume = data['tick_volume'].tail(20).mean()

        return recent_volume > avg_volume * self.min_volume_confirmation

    def _check_rsi_divergence(self, data: pd.DataFrame, swept_high: bool, swept_low: bool) -> bool:
        """Check for RSI divergence"""
        if len(data) < 10:
            return False

        # Calculate RSI
        rsi = self._calculate_rsi_simple(data, 14)
        if rsi.empty:
            return False

        price_high = data['high'].iloc[-5:].max()
        price_low = data['low'].iloc[-5:].min()
        rsi_high = rsi.iloc[-5:].max()
        rsi_low = rsi.iloc[-5:].min()

        current_rsi = rsi.iloc[-1]
        current_price = data['close'].iloc[-1]

        # Bullish divergence (price makes lower low, RSI makes higher low)
        if swept_low and current_price <= price_low and current_rsi > rsi_low:
            return True

        # Bearish divergence (price makes higher high, RSI makes lower high)
        if swept_high and current_price >= price_high and current_rsi < rsi_high:
            return True

        return False

    def _check_momentum_confirmation(self, data: pd.DataFrame) -> bool:
        """Check momentum confirmation"""
        if len(data) < 5:
            return False

        # Simple momentum calculation
        momentum = data['close'] - data['close'].shift(3)
        recent_momentum = momentum.iloc[-1]

        return abs(recent_momentum) > self.momentum_confirmation_threshold

    def _check_structure_confirmation(self, data: pd.DataFrame) -> bool:
        """Check market structure confirmation"""
        if len(data) < 10:
            return False

        # Look for higher highs/higher lows or lower highs/lower lows
        highs = data['high'].iloc[-self.structure_confirmation_bars:]
        lows = data['low'].iloc[-self.structure_confirmation_bars:]

        # Check for consistent direction
        high_trend = all(highs.iloc[i] >= highs.iloc[i-1] for i in range(1, len(highs)))
        low_trend = all(lows.iloc[i] >= lows.iloc[i-1] for i in range(1, len(lows)))

        return high_trend and low_trend

    def _check_support_resistance(self, data: pd.DataFrame) -> bool:
        """Check if price is at support/resistance level"""
        if len(data) < 20:
            return False

        current_price = data['close'].iloc[-1]
        recent_high = data['high'].iloc[-10:].max()
        recent_low = data['low'].iloc[-10:].min()

        # Check if current price is near recent swing levels
        tolerance = (recent_high - recent_low) * 0.02  # 2% tolerance

        return (abs(current_price - recent_high) < tolerance or
                abs(current_price - recent_low) < tolerance)

    def _confirm_signal(self, direction: str, confirmations: Dict, rejection_analysis: Dict) -> bool:
        """Multi-factor signal confirmation"""
        min_confirmations = 2  # Require at least 2 confirmations
        rejection_strength = rejection_analysis.get("strength", 0)

        # Strong rejection can override some confirmations
        if rejection_strength >= 2:
            min_confirmations = 1

        # Volume is always required for Gold
        if not confirmations.get("volume", False):
            return False

        return confirmations.get("score", 0) >= min_confirmations

    def _calculate_entry_setup(self, direction: str, current_price: float, session_high: float,
                             session_low: float, equilibrium_price: float, confirmations: Dict) -> Dict:
        """Calculate optimal entry setup based on confirmations"""
        if direction == "buy":
            # Conservative stop below recent swing low
            stop_distance = (session_high - session_low) * 0.02  # 2% of range
            stop_loss = session_low - stop_distance

            # Target based on risk-reward and confirmations
            risk = current_price - stop_loss
            rr_multiplier = 1.5 if confirmations["score"] >= 3 else 1.2
            take_profit = current_price + (risk * rr_multiplier)

            # Ensure take profit doesn't exceed equilibrium too much
            max_tp = equilibrium_price + (equilibrium_price - current_price) * 0.5
            take_profit = min(take_profit, max_tp)

        else:  # sell
            # Conservative stop above recent swing high
            stop_distance = (session_high - session_low) * 0.02  # 2% of range
            stop_loss = session_high + stop_distance

            # Target based on risk-reward and confirmations
            risk = stop_loss - current_price
            rr_multiplier = 1.5 if confirmations["score"] >= 3 else 1.2
            take_profit = current_price - (risk * rr_multiplier)

            # Ensure take profit doesn't go below equilibrium too much
            min_tp = equilibrium_price - (current_price - equilibrium_price) * 0.5
            take_profit = max(take_profit, min_tp)

        rr_ratio = abs(take_profit - current_price) / abs(current_price - stop_loss)

        return {
            "entry_price": current_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "rr_ratio": rr_ratio
        }

    def _calculate_signal_quality(self, confirmations: Dict, rejection_analysis: Dict) -> str:
        """Calculate overall signal quality"""
        score = confirmations.get("score", 0)
        strength = rejection_analysis.get("strength", 0)

        total_score = score + strength

        if total_score >= 5:
            return "excellent"
        elif total_score >= 4:
            return "good"
        elif total_score >= 3:
            return "fair"
        else:
            return "weak"

    def _calculate_rsi_simple(self, data: pd.DataFrame, period: int) -> pd.Series:
        """Simple RSI calculation for signal confirmation"""
        if len(data) < period + 1:
            return pd.Series()

        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        return rsi

    def _check_sentiment_confirmation(self, sentiment_data: Dict, swept_high: bool, swept_low: bool) -> bool:
        """Check if sentiment confirms the signal direction"""
        sentiment_score = sentiment_data.get("overall_score", 0.0)
        confidence = sentiment_data.get("confidence", 0.0)

        # Low confidence sentiment doesn't help or hurt
        if confidence < 0.3:
            return True

        # For buy signals (swept low), we want bullish or neutral sentiment
        if swept_low:
            return sentiment_score > -0.2  # Allow if not strongly bearish

        # For sell signals (swept high), we want bearish or neutral sentiment
        if swept_high:
            return sentiment_score < 0.2   # Allow if not strongly bullish

        return True