"""Backtrader execution engine for API-triggered backtests."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import backtrader as bt  # type: ignore
import pandas as pd  # type: ignore

from .strategy_adapter import RuleBasedStrategy, TradeRecorder


def _build_data_feed(config: Dict[str, Any]) -> bt.feeds.PandasData:
    if "ohlcv" in config:
        df = pd.DataFrame(config["ohlcv"])
    else:
        csv_path = config.get("csv_path")
        if not csv_path:
            raise ValueError("Provide either ohlcv data or csv_path for backtest")
        path = Path(csv_path)
        if not path.exists():
            raise FileNotFoundError(f"Backtest CSV file not found: {csv_path}")
        df = pd.read_csv(path)

    if "datetime" in df.columns:
        df["datetime"] = pd.to_datetime(df["datetime"])
        df = df.set_index("datetime")
    elif "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"])
        df = df.set_index("date")
    else:
        raise ValueError("Input data must include `datetime` or `date` column")

    required = {"open", "high", "low", "close"}
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Missing OHLC columns: {', '.join(missing)}")
    if "volume" not in df.columns:
        df["volume"] = 0

    return bt.feeds.PandasData(dataname=df)


def run_backtest(config: Dict[str, Any]) -> Dict[str, Any]:
    """Run a backtest and return summary + trades."""
    cerebro = bt.Cerebro()
    initial_cash = float(config.get("initial_cash", 10000))
    stake = float(config.get("stake", 1.0))

    data_feed = _build_data_feed(config)
    cerebro.adddata(data_feed)
    cerebro.broker.setcash(initial_cash)
    cerebro.addstrategy(
        RuleBasedStrategy,
        rules_config=config.get("rules_config", {}),
        stake=stake,
    )

    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name="trades")
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name="drawdown")
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name="sharpe")
    cerebro.addanalyzer(TradeRecorder, _name="trade_recorder")

    results = cerebro.run()
    strategy = results[0]

    final_value = float(cerebro.broker.getvalue())
    total_return_pct = ((final_value - initial_cash) / initial_cash) * 100.0 if initial_cash else 0.0

    trade_analysis = strategy.analyzers.trades.get_analysis()
    drawdown_analysis = strategy.analyzers.drawdown.get_analysis()
    sharpe_analysis = strategy.analyzers.sharpe.get_analysis()
    recorded_trades: List[Dict[str, Any]] = strategy.analyzers.trade_recorder.get_analysis()

    won_total = int(trade_analysis.get("won", {}).get("total", 0) or 0)
    lost_total = int(trade_analysis.get("lost", {}).get("total", 0) or 0)
    total_trades = int(won_total + lost_total)
    win_rate = float((won_total / total_trades) * 100.0) if total_trades else 0.0
    max_drawdown = float(drawdown_analysis.get("max", {}).get("drawdown", 0.0) or 0.0)
    sharpe_ratio = float(sharpe_analysis.get("sharperatio", 0.0) or 0.0)

    return {
        "summary": {
            "initial_cash": initial_cash,
            "final_value": round(final_value, 2),
            "total_return_pct": round(total_return_pct, 2),
            "total_trades": total_trades,
            "winning_trades": won_total,
            "losing_trades": lost_total,
            "win_rate": round(win_rate, 2),
            "max_drawdown_pct": round(max_drawdown, 2),
            "sharpe_ratio": round(sharpe_ratio, 4),
        },
        "trades": recorded_trades,
    }

