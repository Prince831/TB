"""
Market Regime Detector
Detects market regime for Gold trading: trending, ranging, or chaotic
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple
from datetime import datetime, time
from enum import Enum


class MarketRegime(Enum):
    TRENDING = "trending"
    RANGING = "ranging"
    CHAOTIC = "chaotic"
    UNCLEAR = "unclear"


class MarketRegimeDetector:
    """Detects market regime for Gold trading"""

    def __init__(self, market_data_handler):
        self.market_data = market_data_handler
        self.symbol = "XAUUSD"

        # Regime detection parameters
        self.atr_period = 14
        self.ma_period = 50
        self.higher_tf_ma_period = 21  # H1 timeframe
        self.volatility_lookback = 20
        self.trend_threshold = 0.001  # 0.1% slope threshold
        self.atr_expansion_threshold = 1.2  # 20% expansion

    def detect_regime(self, current_time: Optional[datetime] = None) -> Tuple[MarketRegime, Dict]:
        """
        Detect current market regime
        Returns: (regime, regime_data)
        """
        if current_time is None:
            current_time = datetime.now()

        # Get data for different timeframes
        h1_data = self.market_data.get_rates(self.symbol, 'H1', count=100)
        h4_data = self.market_data.get_rates(self.symbol, 'H4', count=50)
        m15_data = self.market_data.get_rates(self.symbol, 'M15', count=200)

        if h1_data is None or h4_data is None or m15_data is None:
            return MarketRegime.UNCLEAR, {"error": "Insufficient market data"}

        # Calculate regime indicators
        regime_data = {}

        # 1. ATR Analysis (volatility)
        h1_atr = self._calculate_atr(h1_data, self.atr_period)
        h4_atr = self._calculate_atr(h4_data, self.atr_period)

        if len(h1_atr) < 2 or len(h4_atr) < 2:
            return MarketRegime.UNCLEAR, {"error": "Insufficient ATR data"}

        current_atr = h1_atr.iloc[-1]
        prev_atr = h1_atr.iloc[-2]
        atr_expansion = current_atr / prev_atr if prev_atr > 0 else 1.0

        regime_data['atr_current'] = current_atr
        regime_data['atr_expansion'] = atr_expansion

        # 2. Higher timeframe structure (H4)
        h4_structure = self._analyze_market_structure(h4_data)
        regime_data['h4_structure'] = h4_structure

        # 3. Moving average slope (trend strength)
        h1_ma_slope = self._calculate_ma_slope(h1_data, self.ma_period)
        regime_data['ma_slope'] = h1_ma_slope

        # 4. Volatility clustering
        volatility_cluster = self._check_volatility_clustering(m15_data, self.volatility_lookback)
        regime_data['volatility_cluster'] = volatility_cluster

        # Determine regime
        regime = self._classify_regime(
            atr_expansion, h4_structure, h1_ma_slope, volatility_cluster
        )

        regime_data['regime'] = regime.value
        return regime, regime_data

    def _calculate_atr(self, data: pd.DataFrame, period: int) -> pd.Series:
        """Calculate Average True Range"""
        high = data['high']
        low = data['low']
        close = data['close']

        # True Range
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

        # ATR
        atr = tr.rolling(window=period).mean()
        return atr

    def _analyze_market_structure(self, data: pd.DataFrame) -> Dict:
        """Analyze higher timeframe market structure"""
        if len(data) < 10:
            return {"type": "unclear", "strength": 0}

        highs = data['high']
        lows = data['low']

        # Find recent swing points
        recent_high = highs.iloc[-10:].max()
        recent_low = lows.iloc[-10:].min()

        current_price = data['close'].iloc[-1]

        # Check for higher highs/higher lows (bullish trend)
        hh_count = sum(1 for i in range(-10, -1) if highs.iloc[i] > highs.iloc[i-1])
        hl_count = sum(1 for i in range(-10, -1) if lows.iloc[i] > lows.iloc[i-1])

        # Check for lower highs/lower lows (bearish trend)
        lh_count = sum(1 for i in range(-10, -1) if highs.iloc[i] < highs.iloc[i-1])
        ll_count = sum(1 for i in range(-10, -1) if lows.iloc[i] < lows.iloc[i-1])

        if hh_count >= 3 and hl_count >= 3:
            return {"type": "bullish_trend", "strength": min(hh_count, hl_count) / 5}
        elif lh_count >= 3 and ll_count >= 3:
            return {"type": "bearish_trend", "strength": min(lh_count, ll_count) / 5}
        else:
            return {"type": "sideways", "strength": 0}

    def _calculate_ma_slope(self, data: pd.DataFrame, period: int) -> float:
        """Calculate slope of moving average (trend strength)"""
        if len(data) < period + 5:
            return 0.0

        ma = data['close'].rolling(window=period).mean()
        recent_ma = ma.iloc[-5:]

        if len(recent_ma) < 5:
            return 0.0

        # Linear regression slope
        x = np.arange(len(recent_ma))
        slope, _ = np.polyfit(x, recent_ma.values, 1)

        # Normalize by current price
        current_price = data['close'].iloc[-1]
        normalized_slope = slope / current_price if current_price > 0 else 0

        return normalized_slope

    def _check_volatility_clustering(self, data: pd.DataFrame, lookback: int) -> bool:
        """Check for volatility clustering (abnormal volatility)"""
        if len(data) < lookback + 10:
            return False

        # Calculate returns
        returns = data['close'].pct_change()

        # Rolling volatility
        rolling_vol = returns.rolling(window=lookback).std()

        # Check if current volatility is significantly higher than recent average
        current_vol = rolling_vol.iloc[-1]
        avg_vol = rolling_vol.iloc[-lookback:-1].mean()

        if avg_vol == 0:
            return False

        vol_ratio = current_vol / avg_vol
        return vol_ratio > 2.0  # 2x normal volatility

    def _classify_regime(self, atr_expansion: float, h4_structure: Dict,
                        ma_slope: float, volatility_cluster: bool) -> MarketRegime:
        """Classify market regime based on indicators"""

        # Chaotic regime (high volatility, unclear structure)
        if volatility_cluster or atr_expansion > self.atr_expansion_threshold * 1.5:
            return MarketRegime.CHAOTIC

        # Trending regime (strong slope + clear structure)
        slope_strength = abs(ma_slope)
        structure_strength = h4_structure.get('strength', 0)

        if slope_strength > self.trend_threshold and structure_strength > 0.4:
            return MarketRegime.TRENDING

        # Ranging regime (low ATR expansion + flat structure)
        if atr_expansion < 1.1 and structure_strength < 0.3 and slope_strength < self.trend_threshold * 0.5:
            return MarketRegime.RANGING

        # Unclear regime
        return MarketRegime.UNCLEAR

    def is_trading_allowed(self, regime: MarketRegime) -> bool:
        """Check if trading is allowed in current regime"""
        return regime in [MarketRegime.TRENDING, MarketRegime.RANGING]

    def get_regime_description(self, regime: MarketRegime) -> str:
        """Get human-readable regime description"""
        descriptions = {
            MarketRegime.TRENDING: "Strong trend detected - suitable for trend-following strategies",
            MarketRegime.RANGING: "Range-bound market - suitable for mean-reversion strategies",
            MarketRegime.CHAOTIC: "High volatility/chaotic conditions - avoid trading",
            MarketRegime.UNCLEAR: "Unclear market conditions - wait for better setup"
        }
        return descriptions.get(regime, "Unknown regime")