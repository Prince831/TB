"""
Market Regime Detector
Detects market regime for Gold trading: trending, ranging, or chaotic
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple, List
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

        # Enhanced regime detection parameters
        self.atr_period = 14
        self.ma_period = 50
        self.higher_tf_ma_period = 21  # H1 timeframe
        self.volatility_lookback = 20
        self.trend_threshold = 0.001  # 0.1% slope threshold
        self.atr_expansion_threshold = 1.2  # 20% expansion

        # New indicators for enhanced analysis
        self.rsi_period = 14
        self.bb_period = 20
        self.bb_std = 2.0
        self.adx_period = 14
        self.volume_ma_period = 20
        self.momentum_period = 10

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

        # Calculate comprehensive regime indicators
        regime_data = {}

        # 1. Volatility Analysis (ATR + Bollinger Bands)
        h1_atr = self._calculate_atr(h1_data, self.atr_period)
        h4_atr = self._calculate_atr(h4_data, self.atr_period)
        bb_analysis = self._calculate_bollinger_analysis(h1_data, self.bb_period, self.bb_std)

        if len(h1_atr) < 2 or len(h4_atr) < 2:
            return MarketRegime.UNCLEAR, {"error": "Insufficient ATR data"}

        current_atr = h1_atr.iloc[-1]
        prev_atr = h1_atr.iloc[-2]
        atr_expansion = current_atr / prev_atr if prev_atr > 0 else 1.0

        regime_data['atr_current'] = current_atr
        regime_data['atr_expansion'] = atr_expansion
        regime_data['bb_squeeze'] = bb_analysis['squeeze']
        regime_data['bb_position'] = bb_analysis['position']

        # 2. Momentum & Oscillators (RSI + Momentum)
        rsi = self._calculate_rsi(h1_data, self.rsi_period)
        momentum = self._calculate_momentum(h1_data, self.momentum_period)

        regime_data['rsi'] = rsi.iloc[-1] if not rsi.empty else 50
        regime_data['momentum'] = momentum.iloc[-1] if not momentum.empty else 0

        # 3. Enhanced Trend Strength Analysis
        trend_analysis = self._comprehensive_trend_analysis(h1_data, h4_data)

        regime_data['adx'] = trend_analysis['adx']
        regime_data['ma_slope'] = trend_analysis['slope']
        regime_data['trend_strength'] = trend_analysis['strength']
        regime_data['trend_quality'] = trend_analysis['quality']
        regime_data['multi_timeframe_confirmation'] = trend_analysis['mtf_confirmation']
        regime_data['h4_structure'] = trend_analysis['structure']

        # 4. Volume Analysis
        volume_analysis = self._analyze_volume(h1_data, self.volume_ma_period)
        regime_data['volume_trend'] = volume_analysis['trend']
        regime_data['volume_confirmation'] = volume_analysis['confirmation']

        # 5. Enhanced Market Microstructure Analysis
        microstructure = self._analyze_microstructure_enhanced(m15_data, h1_data)
        regime_data['microstructure'] = microstructure
        regime_data['market_efficiency'] = microstructure.get('efficiency', 0.5)
        regime_data['liquidity_quality'] = microstructure.get('liquidity_quality', 0.5)

        # 6. Volatility Clustering
        volatility_cluster = self._check_volatility_clustering(m15_data, self.volatility_lookback)
        regime_data['volatility_cluster'] = volatility_cluster

        # 7. Session Analysis
        session_analysis = self._analyze_session_characteristics(h1_data, current_time)
        regime_data['session_analysis'] = session_analysis

        # Determine regime with enhanced logic
        regime = self._classify_regime_enhanced(regime_data)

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

    def _calculate_rsi(self, data: pd.DataFrame, period: int) -> pd.Series:
        """Calculate Relative Strength Index"""
        if len(data) < period + 1:
            return pd.Series()

        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        return rsi

    def _calculate_bollinger_analysis(self, data: pd.DataFrame, period: int, std_dev: float) -> Dict:
        """Calculate Bollinger Bands analysis"""
        if len(data) < period:
            return {"squeeze": False, "position": 0.0}

        sma = data['close'].rolling(window=period).mean()
        std = data['close'].rolling(window=period).std()
        upper_bb = sma + (std * std_dev)
        lower_bb = sma - (std * std_dev)

        current_price = data['close'].iloc[-1]
        upper = upper_bb.iloc[-1]
        lower = lower_bb.iloc[-1]
        sma_val = sma.iloc[-1]

        # Calculate position within bands (0 = lower, 1 = upper)
        if upper > lower:
            position = (current_price - lower) / (upper - lower)
        else:
            position = 0.5

        # Check for squeeze (bands contracting)
        bb_width = (upper - lower) / sma_val if sma_val > 0 else 0

        # Calculate average width over last 20 periods for squeeze detection
        if hasattr(sma, '__len__') and len(sma) > 1:
            recent_widths = []
            for i in range(max(0, len(sma) - 20), len(sma)):
                if i < len(upper) and i < len(lower) and sma.iloc[i] > 0:
                    width = (upper.iloc[i] - lower.iloc[i]) / sma.iloc[i]
                    recent_widths.append(width)
            avg_bb_width = sum(recent_widths) / len(recent_widths) if recent_widths else bb_width
        else:
            avg_bb_width = bb_width

        squeeze = bb_width < (avg_bb_width * 0.8) if avg_bb_width > 0 else False

        return {
            "squeeze": squeeze,
            "position": position,
            "width": bb_width,
            "upper": upper,
            "lower": lower,
            "sma": sma_val
        }

    def _calculate_adx(self, data: pd.DataFrame, period: int) -> pd.Series:
        """Calculate Average Directional Index"""
        if len(data) < period + 1:
            return pd.Series()

        high = data['high']
        low = data['low']
        close = data['close']

        # Calculate True Range
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

        # Calculate Directional Movement
        dm_plus = np.where((high - high.shift(1)) > (low.shift(1) - low), high - high.shift(1), 0)
        dm_minus = np.where((low.shift(1) - low) > (high - high.shift(1)), low.shift(1) - low, 0)

        # Smooth with Wilder's smoothing
        atr = tr.rolling(window=period).mean()
        di_plus = (pd.Series(dm_plus).rolling(window=period).mean() / atr) * 100
        di_minus = (pd.Series(dm_minus).rolling(window=period).mean() / atr) * 100

        # Calculate ADX
        dx = (abs(di_plus - di_minus) / (di_plus + di_minus)) * 100
        adx = dx.rolling(window=period).mean()

        return adx

    def _calculate_momentum(self, data: pd.DataFrame, period: int) -> pd.Series:
        """Calculate momentum indicator"""
        if len(data) < period:
            return pd.Series()

        momentum = data['close'] - data['close'].shift(period)
        return momentum

    def _analyze_volume(self, data: pd.DataFrame, period: int) -> Dict:
        """Enhanced volume analysis for Gold CFD trading"""
        if 'tick_volume' not in data.columns or len(data) < period:
            return {
                "trend": "neutral",
                "confirmation": False,
                "liquidity_score": 0.5,
                "volume_clusters": [],
                "gold_specific_metrics": {}
            }

        volume = data['tick_volume']

        # Gold-specific volume analysis
        volume_analysis = self._gold_volume_analysis(data, period)

        # Volume trend analysis
        volume_trend = self._calculate_volume_trend(volume, period)

        # Volume confirmation with Gold-specific logic
        confirmation = self._gold_volume_confirmation(data, volume, period)

        # Liquidity analysis (important for Gold sweeps)
        liquidity_score = self._calculate_liquidity_score(volume, period)

        # Volume clusters (high volume periods)
        volume_clusters = self._identify_volume_clusters(volume, period)

        return {
            "trend": volume_trend,
            "confirmation": confirmation,
            "liquidity_score": liquidity_score,
            "volume_clusters": volume_clusters,
            "gold_specific_metrics": volume_analysis
        }

    def _gold_volume_analysis(self, data: pd.DataFrame, period: int) -> Dict:
        """Gold-specific volume metrics"""
        volume = data['tick_volume']

        # Volume weighted average price (VWAP) for Gold
        typical_price = (data['high'] + data['low'] + data['close']) / 3
        vwap = (typical_price * volume).cumsum() / volume.cumsum()

        # Volume profile analysis
        price_bins = pd.cut(data['close'], bins=10)
        volume_profile = data.groupby(price_bins)['tick_volume'].sum()

        # High volume price levels (liquidity zones)
        high_volume_levels = volume_profile[volume_profile > volume_profile.quantile(0.8)]

        return {
            "vwap": vwap.iloc[-1] if not vwap.empty else data['close'].iloc[-1],
            "volume_profile": volume_profile.to_dict(),
            "high_volume_levels": len(high_volume_levels),
            "volume_concentration": volume_profile.max() / volume_profile.sum() if volume_profile.sum() > 0 else 0
        }

    def _calculate_volume_trend(self, volume: pd.Series, period: int) -> str:
        """Calculate volume trend with multiple timeframes"""
        if len(volume) < period * 2:
            return "neutral"

        # Short-term trend (last 5 bars)
        short_term = volume.tail(5).mean()
        short_term_ma = volume.tail(period).mean()

        # Medium-term trend (last 20 bars)
        medium_term = volume.tail(20).mean()
        medium_term_ma = volume.tail(period * 2).mean()

        # Determine trend strength
        short_ratio = short_term / short_term_ma if short_term_ma > 0 else 1
        medium_ratio = medium_term / medium_term_ma if medium_term_ma > 0 else 1

        if short_ratio > 1.2 and medium_ratio > 1.1:
            return "strongly_increasing"
        elif short_ratio > 1.1 and medium_ratio > 1.05:
            return "increasing"
        elif short_ratio < 0.9 and medium_ratio < 0.95:
            return "decreasing"
        elif short_ratio < 0.8 and medium_ratio < 0.9:
            return "strongly_decreasing"
        else:
            return "neutral"

    def _gold_volume_confirmation(self, data: pd.DataFrame, volume: pd.Series, period: int) -> bool:
        """Gold-specific volume confirmation logic"""
        if len(data) < period + 5:
            return False

        # Price change
        price_change = data['close'].pct_change(period).iloc[-1]

        # Volume change (Gold CFDs often have different volume patterns)
        volume_change = volume.pct_change(period).iloc[-1]

        # For Gold, volume confirmation is more nuanced
        # High volume on price moves is confirmatory
        # But low volume can also be significant in thin markets

        price_magnitude = abs(price_change)
        volume_magnitude = abs(volume_change)

        # Strong price moves should have volume confirmation
        if price_magnitude > 0.005:  # 0.5% price move
            return volume_magnitude > 0.5  # Significant volume change

        # Moderate price moves can work with moderate volume
        if price_magnitude > 0.002:  # 0.2% price move
            return volume_magnitude > 0.2

        # Small moves need strong volume to be confirmatory
        return volume_magnitude > 1.0

    def _calculate_liquidity_score(self, volume: pd.Series, period: int) -> float:
        """Calculate liquidity score for Gold trading"""
        if len(volume) < period:
            return 0.5

        # Liquidity is based on consistent volume levels
        volume_std = volume.tail(period).std()
        volume_mean = volume.tail(period).mean()

        # Coefficient of variation (lower is more liquid)
        cv = volume_std / volume_mean if volume_mean > 0 else 1

        # Convert to liquidity score (0-1, higher is more liquid)
        liquidity_score = max(0, min(1, 1 - cv))

        return liquidity_score

    def _identify_volume_clusters(self, volume: pd.Series, period: int) -> List[Dict]:
        """Identify high volume clusters (important for Gold sweeps)"""
        if len(volume) < period:
            return []

        volume_ma = volume.rolling(window=period).mean()
        volume_std = volume.rolling(window=period).std()

        # High volume threshold (2 standard deviations above mean)
        high_volume_threshold = volume_ma + (volume_std * 2)

        # Find clusters of high volume
        clusters = []
        current_cluster = None

        for i in range(len(volume)):
            if volume.iloc[i] > high_volume_threshold.iloc[i]:
                if current_cluster is None:
                    current_cluster = {"start": i, "volumes": []}
                current_cluster["volumes"].append(volume.iloc[i])
            else:
                if current_cluster is not None:
                    current_cluster["end"] = i - 1
                    current_cluster["avg_volume"] = sum(current_cluster["volumes"]) / len(current_cluster["volumes"])
                    current_cluster["duration"] = len(current_cluster["volumes"])
                    clusters.append(current_cluster)
                    current_cluster = None

        # Close any open cluster
        if current_cluster is not None:
            current_cluster["end"] = len(volume) - 1
            current_cluster["avg_volume"] = sum(current_cluster["volumes"]) / len(current_cluster["volumes"])
            current_cluster["duration"] = len(current_cluster["volumes"])
            clusters.append(current_cluster)

        return clusters

    def _comprehensive_trend_analysis(self, h1_data: pd.DataFrame, h4_data: pd.DataFrame) -> Dict:
        """Comprehensive trend analysis with multiple metrics"""
        if len(h1_data) < 20 or len(h4_data) < 10:
            return {
                "adx": 20,
                "slope": 0.0,
                "strength": 0,
                "quality": 0.0,
                "mtf_confirmation": False,
                "structure": {"type": "unclear", "strength": 0}
            }

        # ADX for trend strength
        adx = self._calculate_adx(h1_data, self.adx_period)
        adx_value = adx.iloc[-1] if not adx.empty else 20

        # Multiple MA slopes for robustness
        slope_short = self._calculate_ma_slope(h1_data, 10)  # 10-period slope
        slope_medium = self._calculate_ma_slope(h1_data, 21)  # 21-period slope
        slope_long = self._calculate_ma_slope(h1_data, 50)   # 50-period slope

        # Weighted slope (more weight on recent)
        combined_slope = (slope_short * 0.5) + (slope_medium * 0.3) + (slope_long * 0.2)

        # Market structure analysis
        h4_structure = self._analyze_market_structure(h4_data)

        # Multi-timeframe confirmation
        mtf_confirmation = self._check_multi_timeframe_confirmation(h1_data, h4_data)

        # Trend strength score (0-10)
        strength_score = self._calculate_trend_strength_score(
            adx_value, combined_slope, h4_structure, mtf_confirmation
        )

        # Trend quality (0-1)
        quality_score = self._calculate_trend_quality(
            h1_data, adx_value, combined_slope, h4_structure
        )

        return {
            "adx": adx_value,
            "slope": combined_slope,
            "strength": strength_score,
            "quality": quality_score,
            "mtf_confirmation": mtf_confirmation,
            "structure": h4_structure
        }

    def _check_multi_timeframe_confirmation(self, h1_data: pd.DataFrame, h4_data: pd.DataFrame) -> bool:
        """Check if trend is confirmed across multiple timeframes"""
        if len(h1_data) < 20 or len(h4_data) < 5:
            return False

        # H1 trend direction
        h1_slope = self._calculate_ma_slope(h1_data, 21)
        h1_trend = "bullish" if h1_slope > 0.0002 else "bearish" if h1_slope < -0.0002 else "neutral"

        # H4 trend direction
        h4_slope = self._calculate_ma_slope(h4_data, 21)
        h4_trend = "bullish" if h4_slope > 0.0005 else "bearish" if h4_slope < -0.0005 else "neutral"

        # Structure confirmation
        h4_structure = self._analyze_market_structure(h4_data)
        structure_trend = h4_structure.get("type", "sideways")

        # Confirm if all timeframes agree
        trend_agreement = h1_trend == h4_trend != "neutral"
        structure_agreement = (
            (h1_trend == "bullish" and "bullish" in structure_trend) or
            (h1_trend == "bearish" and "bearish" in structure_trend)
        )

        return trend_agreement and structure_agreement

    def _calculate_trend_strength_score(self, adx: float, slope: float, structure: Dict, mtf: bool) -> int:
        """Calculate trend strength score (0-10)"""
        score = 0

        # ADX contribution (0-4 points)
        if adx > 30:
            score += 4
        elif adx > 25:
            score += 3
        elif adx > 20:
            score += 2
        elif adx > 15:
            score += 1

        # Slope contribution (0-3 points)
        slope_strength = abs(slope)
        if slope_strength > 0.001:
            score += 3
        elif slope_strength > 0.0005:
            score += 2
        elif slope_strength > 0.0002:
            score += 1

        # Structure contribution (0-2 points)
        structure_strength = structure.get("strength", 0)
        if structure_strength > 0.7:
            score += 2
        elif structure_strength > 0.4:
            score += 1

        # Multi-timeframe confirmation (0-1 point)
        if mtf:
            score += 1

        return min(10, score)  # Cap at 10

    def _calculate_trend_quality(self, data: pd.DataFrame, adx: float, slope: float, structure: Dict) -> float:
        """Calculate trend quality score (0-1)"""
        quality_factors = []

        # Consistency factor (how steady the trend is)
        returns = data['close'].pct_change()
        consistency = 1 - (returns.std() / abs(returns.mean())) if returns.mean() != 0 else 0
        quality_factors.append(min(1, max(0, consistency)))

        # ADX quality (higher ADX = better quality)
        adx_quality = min(1, adx / 40)  # 40 ADX = perfect quality
        quality_factors.append(adx_quality)

        # Structure quality
        structure_quality = structure.get("strength", 0)
        quality_factors.append(structure_quality)

        # Slope quality (smooth slope is better)
        slope_quality = min(1, abs(slope) * 1000)  # Normalize slope
        quality_factors.append(slope_quality)

        # Average quality score
        return sum(quality_factors) / len(quality_factors) if quality_factors else 0.0

    def _analyze_microstructure_enhanced(self, m15_data: pd.DataFrame, h1_data: pd.DataFrame) -> Dict:
        """Enhanced market microstructure analysis for Gold"""
        if len(m15_data) < 20 or len(h1_data) < 5:
            return {
                "order_flow": "neutral",
                "efficiency": 0.5,
                "liquidity_quality": 0.5,
                "market_impact": 0.0,
                "order_book_pressure": "neutral"
            }

        # Multi-timeframe order flow analysis
        m15_flow = self._analyze_order_flow(m15_data)
        h1_flow = self._analyze_order_flow(h1_data)

        # Determine dominant order flow
        if m15_flow["strength"] > 0.6 and h1_flow["direction"] == m15_flow["direction"]:
            order_flow = m15_flow["direction"]
            confidence = min(1.0, (m15_flow["strength"] + h1_flow["strength"]) / 2)
        else:
            order_flow = "neutral"
            confidence = 0.5

        # Market efficiency analysis
        efficiency = self._calculate_market_efficiency(m15_data)

        # Liquidity quality assessment
        liquidity_quality = self._assess_liquidity_quality(m15_data, h1_data)

        # Market impact analysis
        market_impact = self._analyze_market_impact(m15_data)

        # Order book pressure
        order_book_pressure = self._analyze_order_book_pressure(m15_data)

        return {
            "order_flow": order_flow,
            "order_flow_confidence": confidence,
            "efficiency": efficiency,
            "liquidity_quality": liquidity_quality,
            "market_impact": market_impact,
            "order_book_pressure": order_book_pressure,
            "microstructure_health": (efficiency + liquidity_quality) / 2
        }

    def _analyze_order_flow(self, data: pd.DataFrame) -> Dict:
        """Analyze order flow from price action"""
        if len(data) < 10:
            return {"direction": "neutral", "strength": 0.0}

        # Analyze candle patterns and volume
        candles = []
        for i in range(1, len(data)):
            candle = {
                "direction": "bullish" if data['close'].iloc[i] > data['open'].iloc[i] else "bearish",
                "body_size": abs(data['close'].iloc[i] - data['open'].iloc[i]),
                "wick_ratio": abs(data['high'].iloc[i] - data['low'].iloc[i]) / max(0.0001, abs(data['close'].iloc[i] - data['open'].iloc[i])),
                "volume": data.get('tick_volume', pd.Series([1] * len(data))).iloc[i] if 'tick_volume' in data.columns else 1
            }
            candles.append(candle)

        # Calculate order flow metrics
        bullish_candles = sum(1 for c in candles if c["direction"] == "bullish")
        bearish_candles = len(candles) - bullish_candles

        # Weighted by volume and body size
        bullish_weight = sum(c["volume"] * c["body_size"] for c in candles if c["direction"] == "bullish")
        bearish_weight = sum(c["volume"] * c["body_size"] for c in candles if c["direction"] == "bearish")

        total_weight = bullish_weight + bearish_weight

        if total_weight == 0:
            return {"direction": "neutral", "strength": 0.0}

        bullish_ratio = bullish_weight / total_weight
        bearish_ratio = bearish_weight / total_weight

        if bullish_ratio > 0.6:
            direction = "bullish"
            strength = bullish_ratio
        elif bearish_ratio > 0.6:
            direction = "bearish"
            strength = bearish_ratio
        else:
            direction = "neutral"
            strength = 0.5

        return {"direction": direction, "strength": strength}

    def _calculate_market_efficiency(self, data: pd.DataFrame) -> float:
        """Calculate market efficiency (random walk vs mean reversion)"""
        if len(data) < 30:
            return 0.5

        # Calculate autocorrelation of returns
        returns = data['close'].pct_change().dropna()
        if len(returns) < 10:
            return 0.5

        # Autocorrelation at lag 1 (momentum) and lag 5 (mean reversion)
        autocorr_1 = returns.autocorr(lag=1) if len(returns) > 1 else 0
        autocorr_5 = returns.autocorr(lag=5) if len(returns) > 5 else 0

        # Efficiency score (0-1, higher = more efficient/random walk)
        # Low autocorrelation = efficient market
        efficiency = 1 - abs(autocorr_1) * 0.7 - abs(autocorr_5) * 0.3
        return max(0, min(1, efficiency))

    def _assess_liquidity_quality(self, m15_data: pd.DataFrame, h1_data: pd.DataFrame) -> float:
        """Assess liquidity quality for Gold trading"""
        if len(m15_data) < 20 or len(h1_data) < 5:
            return 0.5

        # Volume consistency
        if 'tick_volume' in m15_data.columns:
            volume_cv = m15_data['tick_volume'].tail(20).std() / m15_data['tick_volume'].tail(20).mean()
            volume_consistency = 1 - min(1, volume_cv)  # Lower CV = more consistent = better liquidity
        else:
            volume_consistency = 0.5

        # Price slippage analysis (how much price moves against orders)
        h1_returns = h1_data['close'].pct_change().dropna()
        slippage_proxy = h1_returns.std() * 100  # Daily volatility as slippage proxy

        # Lower volatility = better liquidity (less slippage)
        slippage_quality = max(0, 1 - slippage_proxy / 2)  # Assume 2% daily vol is max

        # Spread cost (if available, otherwise use volatility proxy)
        spread_quality = 1 - min(1, slippage_proxy / 1)  # Assume 1% spread is max

        # Combined liquidity score
        liquidity_score = (volume_consistency * 0.4 + slippage_quality * 0.3 + spread_quality * 0.3)

        return liquidity_score

    def _analyze_market_impact(self, data: pd.DataFrame) -> float:
        """Analyze market impact of orders (price movement per volume)"""
        if len(data) < 20 or 'tick_volume' not in data.columns:
            return 0.0

        # Calculate price impact per unit volume
        returns = data['close'].pct_change().abs()
        volumes = data['tick_volume']

        # Rolling correlation between volume and price movement
        correlation = returns.rolling(10).corr(volumes)

        # Average absolute correlation as market impact measure
        impact = correlation.abs().tail(10).mean()

        return impact if not pd.isna(impact) else 0.0

    def _analyze_order_book_pressure(self, data: pd.DataFrame) -> str:
        """Analyze order book pressure from price action"""
        if len(data) < 10:
            return "neutral"

        # Analyze wick patterns (potential order book pressure)
        recent_data = data.tail(10)

        long_wicks = 0
        short_wicks = 0

        for i in range(len(recent_data)):
            high = recent_data['high'].iloc[i]
            low = recent_data['low'].iloc[i]
            open_price = recent_data['open'].iloc[i]
            close_price = recent_data['close'].iloc[i]

            body_high = max(open_price, close_price)
            body_low = min(open_price, close_price)

            upper_wick = high - body_high
            lower_wick = body_low - low
            body_size = abs(close_price - open_price)

            # Significant wicks indicate order book pressure
            if upper_wick > body_size * 2:
                long_wicks += 1
            if lower_wick > body_size * 2:
                short_wicks += 1

        if long_wicks > short_wicks + 2:
            return "sell_pressure"
        elif short_wicks > long_wicks + 2:
            return "buy_pressure"
        else:
            return "balanced"

    def _analyze_session_characteristics(self, data: pd.DataFrame, current_time: datetime) -> Dict:
        """Enhanced session analysis with historical patterns"""
        if not current_time:
            return {"session": "unknown", "volatility": "normal"}

        hour = current_time.hour

        # Define sessions with enhanced characteristics
        session_info = {
            "london_open": {
                "hours": (7, 10),
                "expected_volatility": "high",
                "typical_range_pct": 0.8,  # 0.8% typical range
                "trend_bias": "bullish",  # London often bullish
                "volume_multiplier": 1.3
            },
            "ny_open": {
                "hours": (13, 16),
                "expected_volatility": "high",
                "typical_range_pct": 1.0,  # 1.0% typical range
                "trend_bias": "mixed",
                "volume_multiplier": 1.5
            },
            "ny_kill_zone": {
                "hours": (19, 22),
                "expected_volatility": "very_high",
                "typical_range_pct": 1.2,  # 1.2% typical range
                "trend_bias": "continuation",  # Often continues NY session trend
                "volume_multiplier": 1.2
            },
            "asian": {
                "hours": (0, 7),
                "expected_volatility": "low",
                "typical_range_pct": 0.4,  # 0.4% typical range
                "trend_bias": "consolidation",
                "volume_multiplier": 0.7
            }
        }

        # Determine current session
        current_session = "other"
        session_data = {
            "session": "other",
            "expected_volatility": "normal",
            "typical_range_pct": 0.6,
            "trend_bias": "neutral",
            "volume_multiplier": 1.0
        }

        for session_name, info in session_info.items():
            start_hour, end_hour = info["hours"]
            if start_hour <= hour < end_hour:
                current_session = session_name
                session_data = info.copy()
                session_data["session"] = session_name
                break

        # Calculate current session metrics
        recent_volatility = data['close'].pct_change().std() * 100  # Daily volatility %
        current_range = (data['high'].max() - data['low'].min()) / data['close'].iloc[0] * 100

        # Session performance analysis
        session_performance = self._analyze_session_performance(data, current_time)

        return {
            **session_data,
            "current_volatility_pct": recent_volatility,
            "current_range_pct": current_range,
            "is_high_volatility_session": session_data["expected_volatility"] in ["high", "very_high"],
            "session_performance": session_performance,
            "volatility_ratio": recent_volatility / (session_data["typical_range_pct"] * 100 / 16)  # Normalized
        }

    def _analyze_session_performance(self, data: pd.DataFrame, current_time: datetime) -> Dict:
        """Analyze historical performance for current session"""
        if len(data) < 50:
            return {"win_rate": 0.5, "avg_return": 0.0, "confidence": 0.0}

        # This would analyze historical session performance
        # For now, return neutral metrics
        # In a real implementation, this would use stored trade data

        return {
            "win_rate": 0.5,  # Placeholder
            "avg_return": 0.0,  # Placeholder
            "confidence": 0.5   # Placeholder
        }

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

    def _classify_regime_enhanced(self, regime_data: Dict) -> MarketRegime:
        """Enhanced regime classification using multiple indicators"""

        # Extract key metrics
        atr_expansion = regime_data.get('atr_expansion', 1.0)
        adx = regime_data.get('adx', 20)
        ma_slope = abs(regime_data.get('ma_slope', 0))
        structure_strength = regime_data.get('h4_structure', {}).get('strength', 0)
        bb_squeeze = regime_data.get('bb_squeeze', False)
        bb_position = regime_data.get('bb_position', 0.5)
        rsi = regime_data.get('rsi', 50)
        volatility_cluster = regime_data.get('volatility_cluster', False)
        volume_confirmation = regime_data.get('volume_confirmation', False)
        order_flow = regime_data.get('microstructure', {}).get('order_flow', 'neutral')
        session_volatility = regime_data.get('session_analysis', {}).get('is_high_volatility_session', False)

        # Scoring system for regime classification
        trend_score = 0
        range_score = 0
        chaos_score = 0

        # ADX > 25 indicates trending market
        if adx > 25:
            trend_score += 3
        elif adx < 20:
            range_score += 2

        # Strong MA slope indicates trend
        if ma_slope > self.trend_threshold * 2:
            trend_score += 2
        elif ma_slope < self.trend_threshold * 0.5:
            range_score += 2

        # Market structure strength
        if structure_strength > 0.6:
            trend_score += 2
        elif structure_strength < 0.3:
            range_score += 1

        # Bollinger Band analysis
        if bb_squeeze:
            range_score += 1  # Squeeze often precedes breakouts
        elif bb_position < 0.2 or bb_position > 0.8:
            trend_score += 1  # Price at bands indicates continuation

        # RSI extremes
        if rsi > 70 or rsi < 30:
            trend_score += 1  # RSI extremes often confirm trends

        # Volume confirmation
        if volume_confirmation:
            trend_score += 1

        # Order flow alignment
        if order_flow in ['bullish', 'bearish']:
            trend_score += 1

        # Volatility analysis
        if volatility_cluster:
            chaos_score += 2

        if atr_expansion > self.atr_expansion_threshold * 1.3:
            chaos_score += 2
        elif atr_expansion < 1.05:
            range_score += 1

        # Session volatility
        if session_volatility:
            chaos_score += 1

        # Determine regime based on scores
        max_score = max(trend_score, range_score, chaos_score)

        if chaos_score >= 3 or (volatility_cluster and atr_expansion > self.atr_expansion_threshold):
            return MarketRegime.CHAOTIC
        elif trend_score > range_score and trend_score >= 4:
            return MarketRegime.TRENDING
        elif range_score > trend_score and range_score >= 3:
            return MarketRegime.RANGING
        else:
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