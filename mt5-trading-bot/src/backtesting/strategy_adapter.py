"""Backtrader strategy adapter for existing rule configs."""

from __future__ import annotations

from typing import Any, Dict, List

import backtrader as bt  # type: ignore


def _extract_rule_params(rules_config: Dict[str, Any], rule_name: str) -> Dict[str, Any]:
    for rule in rules_config.get("rules", []):
        if rule.get("name") == rule_name and rule.get("enabled", True):
            return rule.get("params", {})
    return {}


class TradeRecorder(bt.Analyzer):
    """Collect closed-trade records for persistence/API responses."""

    def __init__(self) -> None:
        self.trades: List[Dict[str, Any]] = []

    def notify_trade(self, trade: bt.Trade) -> None:  # type: ignore[override]
        if not trade.isclosed:
            return

        side = "buy" if trade.long else "sell"
        entry_dt = bt.num2date(trade.dtopen).isoformat() if trade.dtopen else None
        exit_dt = bt.num2date(trade.dtclose).isoformat() if trade.dtclose else None
        entry_price = trade.price
        pnl = float(trade.pnlcomm)
        pnl_pct = float((pnl / (abs(entry_price * trade.size) or 1.0)) * 100.0)

        self.trades.append(
            {
                "side": side,
                "size": abs(float(getattr(trade, "size", 0) or 0)),
                "price": float(entry_price),
                "pnl": pnl,
                "pnl_pct": pnl_pct,
                "entry_time": entry_dt,
                "exit_time": exit_dt,
                "note": "closed trade",
            }
        )

    def get_analysis(self) -> List[Dict[str, Any]]:  # type: ignore[override]
        return self.trades


class RuleBasedStrategy(bt.Strategy):
    """Adapter from existing rule config to Backtrader strategy behavior.

    Supports initial subset: MA crossover, RSI overbought/oversold, MACD crossover.
    """

    params = (
        ("rules_config", {}),
        ("stake", 1.0),
    )

    def __init__(self) -> None:
        rules_config = self.params.rules_config or {}

        ma = _extract_rule_params(rules_config, "MA_Crossover")
        rsi = _extract_rule_params(rules_config, "RSI_Oversold_Overbought")
        macd = _extract_rule_params(rules_config, "MACD_Crossover")

        self.fast_period = int(ma.get("fast_period", 20))
        self.slow_period = int(ma.get("slow_period", 50))
        self.rsi_period = int(rsi.get("period", 14))
        self.rsi_overbought = float(rsi.get("overbought", 70))
        self.rsi_oversold = float(rsi.get("oversold", 30))
        self.macd_fast = int(macd.get("fast_period", 12))
        self.macd_slow = int(macd.get("slow_period", 26))
        self.macd_signal = int(macd.get("signal_period", 9))

        self.sma_fast = bt.indicators.SMA(self.data.close, period=self.fast_period)
        self.sma_slow = bt.indicators.SMA(self.data.close, period=self.slow_period)
        self.cross = bt.indicators.CrossOver(self.sma_fast, self.sma_slow)

        self.rsi = bt.indicators.RSI(self.data.close, period=self.rsi_period)
        self.macd = bt.indicators.MACD(
            self.data.close,
            period_me1=self.macd_fast,
            period_me2=self.macd_slow,
            period_signal=self.macd_signal,
        )

    def next(self) -> None:
        buy_votes = 0
        sell_votes = 0

        # MA crossover
        if self.cross[0] > 0:
            buy_votes += 1
        elif self.cross[0] < 0:
            sell_votes += 1

        # RSI oversold/overbought
        if self.rsi[0] <= self.rsi_oversold:
            buy_votes += 1
        elif self.rsi[0] >= self.rsi_overbought:
            sell_votes += 1

        # MACD crossover
        if self.macd.macd[0] > self.macd.signal[0]:
            buy_votes += 1
        elif self.macd.macd[0] < self.macd.signal[0]:
            sell_votes += 1

        if not self.position and buy_votes > sell_votes:
            self.buy(size=self.params.stake)
            return

        if not self.position and sell_votes > buy_votes:
            self.sell(size=self.params.stake)
            return

        if self.position.size > 0 and sell_votes > buy_votes:
            self.close()
            self.sell(size=self.params.stake)
        elif self.position.size < 0 and buy_votes > sell_votes:
            self.close()
            self.buy(size=self.params.stake)

