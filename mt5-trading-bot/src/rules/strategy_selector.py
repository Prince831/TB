"""
Strategy Selector
Selects appropriate trading strategy based on market regime and session
"""
from datetime import datetime, time
from typing import Dict, Optional, List
from enum import Enum
from .market_regime_detector import MarketRegime


class TradingStrategy(Enum):
    LIQUIDITY_SWEEP_REVERSAL = "liquidity_sweep_reversal"
    TREND_PULLBACK_CONTINUATION = "trend_pullback_continuation"
    NEWS_AVOIDANCE = "news_avoidance"
    NO_TRADE = "no_trade"


class TradingSession(Enum):
    LONDON_OPEN = "london_open"
    NEW_YORK_OPEN = "ny_open"
    NEW_YORK_KILL_ZONE = "ny_kill_zone"
    ASIAN_SESSION = "asian"
    OTHER = "other"


class StrategySelector:
    """Selects trading strategy based on market conditions"""

    def __init__(self, news_filter):
        self.news_filter = news_filter

        # Session time windows (UTC)
        self.sessions = {
            TradingSession.LONDON_OPEN: (time(7, 0), time(10, 0)),  # 7:00-10:00 UTC
            TradingSession.NEW_YORK_OPEN: (time(13, 30), time(16, 30)),  # 13:30-16:30 UTC
            TradingSession.NEW_YORK_KILL_ZONE: (time(19, 0), time(22, 0)),  # 19:00-22:00 UTC
            TradingSession.ASIAN_SESSION: (time(0, 0), time(7, 0)),  # 00:00-07:00 UTC
        }

        # Strategy performance tracking
        self.strategy_performance = {
            TradingStrategy.LIQUIDITY_SWEEP_REVERSAL: {"win_rate": 0.65, "trades": 0},
            TradingStrategy.TREND_PULLBACK_CONTINUATION: {"win_rate": 0.55, "trades": 0},
        }

    def select_strategy(self, regime: MarketRegime, current_time: Optional[datetime] = None) -> TradingStrategy:
        """
        Select appropriate strategy based on regime and session
        """
        if current_time is None:
            current_time = datetime.now()

        # Check news filter first
        if self.news_filter.is_news_event(current_time):
            return TradingStrategy.NEWS_AVOIDANCE

        # Get current session
        session = self._get_current_session(current_time)

        # Strategy selection logic
        if regime == MarketRegime.RANGING:
            # Use reversal strategy in ranging markets
            if session in [TradingSession.LONDON_OPEN, TradingSession.NEW_YORK_OPEN]:
                return TradingStrategy.LIQUIDITY_SWEEP_REVERSAL

        elif regime == MarketRegime.TRENDING:
            # Use trend continuation in trending markets
            if session in [TradingSession.LONDON_OPEN, TradingSession.NEW_YORK_OPEN,
                          TradingSession.NEW_YORK_KILL_ZONE]:
                return TradingStrategy.TREND_PULLBACK_CONTINUATION

        elif regime == MarketRegime.CHAOTIC:
            # Avoid trading in chaotic conditions
            return TradingStrategy.NO_TRADE

        # Default: no trade
        return TradingStrategy.NO_TRADE

    def _get_current_session(self, current_time: datetime) -> TradingSession:
        """Determine current trading session"""
        current_time_only = current_time.time()

        for session, (start, end) in self.sessions.items():
            if start <= current_time_only < end:
                return session

        return TradingSession.OTHER

    def get_strategy_parameters(self, strategy: TradingStrategy) -> Dict:
        """Get parameters for selected strategy"""

        base_params = {
            "max_risk_per_trade": 0.005,  # 0.5%
            "max_daily_trades": 2,
            "max_daily_loss": 0.01,  # 1%
            "stop_after_losses": 2,
        }

        strategy_params = {
            TradingStrategy.LIQUIDITY_SWEEP_REVERSAL: {
                "target_win_rate": 0.65,
                "rr_ratio": 1.5,  # 1:1.5
                "time_window_minutes": 180,  # 3 hours
                "one_trade_per_session": True,
                "entry_type": "limit",
                "exit_rules": {
                    "partial_tp_at_1r": True,
                    "break_even_after_confirmation": True,
                    "time_based_exit": 60,  # minutes
                }
            },
            TradingStrategy.TREND_PULLBACK_CONTINUATION: {
                "target_win_rate": 0.55,
                "rr_ratio": 2.0,  # 1:2
                "time_window_minutes": 240,  # 4 hours
                "one_trade_per_session": False,
                "entry_type": "market",
                "exit_rules": {
                    "partial_tp_at_1r": True,
                    "break_even_after_confirmation": True,
                    "time_based_exit": 120,  # minutes
                }
            },
            TradingStrategy.NEWS_AVOIDANCE: {
                "avoid_trading_hours": 2,  # hours before/after news
            },
            TradingStrategy.NO_TRADE: {}
        }

        params = base_params.copy()
        if strategy in strategy_params:
            params.update(strategy_params[strategy])

        return params

    def update_strategy_performance(self, strategy: TradingStrategy, win: bool):
        """Update strategy performance metrics"""
        if strategy not in self.strategy_performance:
            return

        perf = self.strategy_performance[strategy]
        perf["trades"] += 1

        # Rolling win rate calculation
        current_win_rate = perf["win_rate"]
        new_win_rate = (current_win_rate * (perf["trades"] - 1) + (1 if win else 0)) / perf["trades"]
        perf["win_rate"] = new_win_rate

    def get_best_strategy_for_regime(self, regime: MarketRegime) -> Optional[TradingStrategy]:
        """Get best performing strategy for current regime"""
        if regime == MarketRegime.RANGING:
            return TradingStrategy.LIQUIDITY_SWEEP_REVERSAL
        elif regime == MarketRegime.TRENDING:
            return TradingStrategy.TREND_PULLBACK_CONTINUATION
        else:
            return None

    def should_trade_today(self, daily_stats: Dict) -> bool:
        """Check if trading should continue today"""
        trades_today = daily_stats.get("trades", 0)
        losses_today = daily_stats.get("losses", 0)
        daily_loss_pct = daily_stats.get("daily_loss_pct", 0.0)

        # Max 2 trades per day
        if trades_today >= 2:
            return False

        # Stop after 2 losses
        if losses_today >= 2:
            return False

        # Daily loss limit 1%
        if daily_loss_pct >= 0.01:
            return False

        return True