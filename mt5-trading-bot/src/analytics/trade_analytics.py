"""
Trade Analytics and Learning
Analyzes trade performance and adapts strategies over time
"""
import json
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from collections import defaultdict
import statistics


class TradeAnalytics:
    """Analyzes trade performance and provides learning insights"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.trades_file = self.data_dir / "trade_history.json"

        # Learning thresholds
        self.min_trades_for_analysis = 50
        self.performance_review_threshold = 200
        self.weak_strategy_threshold = 0.45  # Win rate below 45% considered weak
        self.strong_strategy_threshold = 0.60  # Win rate above 60% considered strong

        # Load existing trade history
        self.trade_history = self._load_trade_history()

    def _load_trade_history(self) -> List[Dict]:
        """Load trade history from file"""
        if self.trades_file.exists():
            try:
                with open(self.trades_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading trade history: {e}")
                return []
        return []

    def _save_trade_history(self):
        """Save trade history to file"""
        try:
            with open(self.trades_file, 'w') as f:
                json.dump(self.trade_history, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving trade history: {e}")

    def record_trade(self, trade_data: Dict):
        """
        Record a completed trade for analysis
        """
        trade_record = {
            "ticket": trade_data.get("ticket"),
            "timestamp": datetime.now().isoformat(),
            "symbol": trade_data.get("symbol", "XAUUSD"),
            "strategy": trade_data.get("strategy", "unknown"),
            "regime": trade_data.get("regime", "unknown"),
            "session": trade_data.get("session", "unknown"),
            "direction": trade_data.get("direction"),
            "entry_price": trade_data.get("entry_price"),
            "exit_price": trade_data.get("exit_price"),
            "stop_loss": trade_data.get("stop_loss"),
            "take_profit": trade_data.get("take_profit"),
            "volume": trade_data.get("volume"),
            "pnl": trade_data.get("pnl", 0),
            "commission": trade_data.get("commission", 0),
            "swap": trade_data.get("swap", 0),
            "exit_reason": trade_data.get("exit_reason", "unknown"),
            "hold_time_minutes": trade_data.get("hold_time_minutes", 0),
            "mae": trade_data.get("mae", 0),  # Maximum Adverse Excursion
            "mfe": trade_data.get("mfe", 0),  # Maximum Favorable Excursion
            "entry_spread": trade_data.get("entry_spread", 0),
            "exit_spread": trade_data.get("exit_spread", 0),
            "is_win": trade_data.get("is_win", False),
            "rr_ratio": trade_data.get("rr_ratio", 0),
            "execution_time_ms": trade_data.get("execution_time_ms", 0)
        }

        self.trade_history.append(trade_record)
        self._save_trade_history()

    def get_performance_summary(self, days: int = 30) -> Dict:
        """Get performance summary for specified period"""
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_trades = [
            trade for trade in self.trade_history
            if datetime.fromisoformat(trade["timestamp"]) > cutoff_date
        ]

        if not recent_trades:
            return {"total_trades": 0, "message": "No trades in period"}

        # Calculate metrics
        total_trades = len(recent_trades)
        winning_trades = [t for t in recent_trades if t["is_win"]]
        win_rate = len(winning_trades) / total_trades if total_trades > 0 else 0

        total_pnl = sum(t["pnl"] for t in recent_trades)
        avg_win = statistics.mean([t["pnl"] for t in winning_trades]) if winning_trades else 0
        avg_loss = abs(statistics.mean([t["pnl"] for t in recent_trades if not t["is_win"]])) if total_trades > len(winning_trades) else 0

        profit_factor = (avg_win * len(winning_trades)) / (avg_loss * (total_trades - len(winning_trades))) if avg_loss > 0 and (total_trades - len(winning_trades)) > 0 else float('inf')

        # Sharpe-like ratio (simplified)
        returns = [t["pnl"] for t in recent_trades]
        if len(returns) > 1:
            sharpe_ratio = statistics.mean(returns) / statistics.stdev(returns) if statistics.stdev(returns) > 0 else 0
        else:
            sharpe_ratio = 0

        return {
            "total_trades": total_trades,
            "win_rate": win_rate,
            "total_pnl": total_pnl,
            "avg_win": avg_win,
            "avg_loss": avg_loss,
            "profit_factor": profit_factor,
            "sharpe_ratio": sharpe_ratio,
            "period_days": days
        }

    def analyze_strategy_performance(self) -> Dict:
        """Analyze performance by strategy"""
        if len(self.trade_history) < self.min_trades_for_analysis:
            return {"message": f"Need at least {self.min_trades_for_analysis} trades for analysis"}

        strategy_stats = defaultdict(lambda: {
            "trades": 0, "wins": 0, "total_pnl": 0, "win_rate": 0,
            "avg_pnl": 0, "profit_factor": 0, "recommendation": "insufficient_data"
        })

        for trade in self.trade_history:
            strategy = trade["strategy"]
            stats = strategy_stats[strategy]

            stats["trades"] += 1
            stats["total_pnl"] += trade["pnl"]

            if trade["is_win"]:
                stats["wins"] += 1

        # Calculate metrics
        for strategy, stats in strategy_stats.items():
            if stats["trades"] > 0:
                stats["win_rate"] = stats["wins"] / stats["trades"]
                stats["avg_pnl"] = stats["total_pnl"] / stats["trades"]

                # Calculate profit factor
                wins = [t["pnl"] for t in self.trade_history if t["strategy"] == strategy and t["is_win"]]
                losses = [abs(t["pnl"]) for t in self.trade_history if t["strategy"] == strategy and not t["is_win"]]

                if losses:
                    stats["profit_factor"] = (sum(wins) / sum(losses)) if sum(losses) > 0 else float('inf')
                else:
                    stats["profit_factor"] = float('inf')

                # Make recommendations
                if stats["trades"] >= self.min_trades_for_analysis:
                    if stats["win_rate"] >= self.strong_strategy_threshold and stats["profit_factor"] > 1.5:
                        stats["recommendation"] = "boost"
                    elif stats["win_rate"] < self.weak_strategy_threshold or stats["profit_factor"] < 0.8:
                        stats["recommendation"] = "reduce"
                    else:
                        stats["recommendation"] = "maintain"
                else:
                    stats["recommendation"] = "insufficient_data"

        return dict(strategy_stats)

    def analyze_regime_performance(self) -> Dict:
        """Analyze performance by market regime"""
        regime_stats = defaultdict(lambda: {
            "trades": 0, "wins": 0, "total_pnl": 0, "win_rate": 0,
            "best_strategy": None, "worst_strategy": None
        })

        for trade in self.trade_history:
            regime = trade["regime"]
            stats = regime_stats[regime]

            stats["trades"] += 1
            stats["total_pnl"] += trade["pnl"]

            if trade["is_win"]:
                stats["wins"] += 1

        # Calculate win rates and find best/worst strategies per regime
        for regime, stats in regime_stats.items():
            if stats["trades"] > 0:
                stats["win_rate"] = stats["wins"] / stats["trades"]

                # Find best and worst strategies for this regime
                regime_trades = [t for t in self.trade_history if t["regime"] == regime]
                strategy_performance = defaultdict(lambda: {"wins": 0, "total": 0})

                for trade in regime_trades:
                    strategy_performance[trade["strategy"]]["total"] += 1
                    if trade["is_win"]:
                        strategy_performance[trade["strategy"]]["wins"] += 1

                strategy_win_rates = {
                    strategy: perf["wins"] / perf["total"]
                    for strategy, perf in strategy_performance.items()
                    if perf["total"] >= 5  # Minimum 5 trades
                }

                if strategy_win_rates:
                    stats["best_strategy"] = max(strategy_win_rates, key=strategy_win_rates.get)
                    stats["worst_strategy"] = min(strategy_win_rates, key=strategy_win_rates.get)

        return dict(regime_stats)

    def analyze_session_performance(self) -> Dict:
        """Analyze performance by trading session"""
        session_stats = defaultdict(lambda: {
            "trades": 0, "wins": 0, "total_pnl": 0, "win_rate": 0,
            "avg_hold_time": 0, "best_day": None, "worst_day": None
        })

        session_trades = defaultdict(list)

        for trade in self.trade_history:
            session = trade["session"]
            stats = session_stats[session]
            trade_date = datetime.fromisoformat(trade["timestamp"]).date()

            stats["trades"] += 1
            stats["total_pnl"] += trade["pnl"]

            if trade["is_win"]:
                stats["wins"] += 1

            session_trades[session].append(trade)

        # Calculate metrics
        for session, stats in session_stats.items():
            if stats["trades"] > 0:
                stats["win_rate"] = stats["wins"] / stats["trades"]

                # Average hold time
                hold_times = [t["hold_time_minutes"] for t in session_trades[session]]
                stats["avg_hold_time"] = statistics.mean(hold_times) if hold_times else 0

                # Best and worst days
                daily_performance = defaultdict(lambda: {"pnl": 0, "trades": 0})
                for trade in session_trades[session]:
                    trade_date = datetime.fromisoformat(trade["timestamp"]).date()
                    daily_performance[trade_date]["pnl"] += trade["pnl"]
                    daily_performance[trade_date]["trades"] += 1

                if daily_performance:
                    best_day = max(daily_performance, key=lambda x: daily_performance[x]["pnl"])
                    worst_day = min(daily_performance, key=lambda x: daily_performance[x]["pnl"])
                    stats["best_day"] = str(best_day)
                    stats["worst_day"] = str(worst_day)

        return dict(session_stats)

    def get_learning_recommendations(self) -> Dict:
        """Generate learning recommendations based on performance analysis"""
        if len(self.trade_history) < self.performance_review_threshold:
            return {
                "ready_for_learning": False,
                "trades_needed": self.performance_review_threshold - len(self.trade_history),
                "message": f"Need {self.performance_review_threshold - len(self.trade_history)} more trades for learning recommendations"
            }

        recommendations = {
            "ready_for_learning": True,
            "strategy_adjustments": {},
            "regime_insights": {},
            "session_optimizations": {},
            "risk_adjustments": {}
        }

        # Strategy recommendations
        strategy_perf = self.analyze_strategy_performance()
        for strategy, stats in strategy_perf.items():
            if stats["recommendation"] == "boost":
                recommendations["strategy_adjustments"][strategy] = {
                    "action": "increase_allocation",
                    "reason": f"Strong performance (WR: {stats['win_rate']:.1%}, PF: {stats['profit_factor']:.2f})"
                }
            elif stats["recommendation"] == "reduce":
                recommendations["strategy_adjustments"][strategy] = {
                    "action": "reduce_allocation",
                    "reason": f"Weak performance (WR: {stats['win_rate']:.1%}, PF: {stats['profit_factor']:.2f})"
                }

        # Regime insights
        regime_perf = self.analyze_regime_performance()
        for regime, stats in regime_perf.items():
            if stats["best_strategy"]:
                recommendations["regime_insights"][regime] = {
                    "recommended_strategy": stats["best_strategy"],
                    "regime_win_rate": stats["win_rate"],
                    "avoid_strategy": stats["worst_strategy"]
                }

        # Session optimizations
        session_perf = self.analyze_session_performance()
        best_session = max(session_perf, key=lambda x: session_perf[x]["win_rate"])
        worst_session = min(session_perf, key=lambda x: session_perf[x]["win_rate"])

        recommendations["session_optimizations"] = {
            "focus_session": best_session,
            "reduce_session": worst_session,
            "best_win_rate": session_perf[best_session]["win_rate"],
            "worst_win_rate": session_perf[worst_session]["win_rate"]
        }

        return recommendations

    def get_mae_mfe_analysis(self) -> Dict:
        """Analyze Maximum Adverse/Favorable Excursions"""
        if not self.trade_history:
            return {"message": "No trade data available"}

        winning_trades = [t for t in self.trade_history if t["is_win"]]
        losing_trades = [t for t in self.trade_history if not t["is_win"]]

        analysis = {
            "total_trades": len(self.trade_history),
            "winning_trades": len(winning_trades),
            "losing_trades": len(losing_trades)
        }

        if winning_trades:
            mae_winners = [t["mae"] for t in winning_trades if t.get("mae", 0) > 0]
            mfe_winners = [t["mfe"] for t in winning_trades if t.get("mfe", 0) > 0]

            analysis["avg_mae_winners"] = statistics.mean(mae_winners) if mae_winners else 0
            analysis["avg_mfe_winners"] = statistics.mean(mfe_winners) if mfe_winners else 0

        if losing_trades:
            mae_losers = [t["mae"] for t in losing_trades if t.get("mae", 0) > 0]
            mfe_losers = [t["mfe"] for t in losing_trades if t.get("mfe", 0) > 0]

            analysis["avg_mae_losers"] = statistics.mean(mae_losers) if mae_losers else 0
            analysis["avg_mfe_losers"] = statistics.mean(mfe_losers) if mfe_losers else 0

        return analysis

    def export_analysis_report(self, filepath: str = None) -> str:
        """Export comprehensive analysis report"""
        if not filepath:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = self.data_dir / f"analysis_report_{timestamp}.json"

        report = {
            "generated_at": datetime.now().isoformat(),
            "total_trades": len(self.trade_history),
            "performance_summary": self.get_performance_summary(),
            "strategy_performance": self.analyze_strategy_performance(),
            "regime_performance": self.analyze_regime_performance(),
            "session_performance": self.analyze_session_performance(),
            "mae_mfe_analysis": self.get_mae_mfe_analysis(),
            "learning_recommendations": self.get_learning_recommendations()
        }

        try:
            with open(filepath, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            return str(filepath)
        except Exception as e:
            return f"Error exporting report: {e}"