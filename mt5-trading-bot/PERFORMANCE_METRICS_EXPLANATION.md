# Performance Metrics Explanation

## Why Metrics Show 0

The performance metrics (Total Profit, Win Rate, Total Trades, Profit Factor, Max Drawdown) **only count closed trades**. This is by design because:

1. **Win Rate** can only be calculated after a trade is closed (won or lost)
2. **Profit Factor** requires knowing final profit/loss of closed trades
3. **Total Profit** should only include realized gains/losses
4. **Max Drawdown** is calculated from completed trading days

## When Metrics Will Update

Metrics will update when:
- A position hits its **Stop Loss** (trade closes at a loss)
- A position hits its **Take Profit** (trade closes at a profit)
- A position is **manually closed** (either by you or the bot)

## Current Status

If you see:
- **Total Trades: 0** → No trades have been closed yet (all positions are still open)
- **Win Rate: 0%** → No completed trades to calculate win rate
- **Total Profit: $0.00** → All profits/losses are unrealized (positions still open)

Once a position closes (hits SL/TP), the statistics will update automatically.

## How to See Open Positions

The **"Current Positions"** section shows all open positions with their current profit/loss (unrealized). This gives you a real-time view of how your trades are performing.

## Viewing Statistics

Statistics are calculated from the `trades` table where `exit_time IS NOT NULL` (closed trades). This ensures accuracy and prevents counting unrealized P&L.

