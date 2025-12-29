# Statistics Update Fix (Win Rate, Total Trades, etc.)

## Issue
Win rate, total trades, profit factor, and other statistics were not updating correctly because closed positions were not being properly detected and trades were not being marked as closed in the database.

## Root Causes

1. **Incorrect MT5 API usage**: `mt5.history_deals_get(ticket=ticket)` was incorrect - the `ticket` parameter refers to deal tickets, not position tickets. We need to use `position_id` to find deals for a position.

2. **Per-symbol sync issue**: `_sync_positions_to_database()` was being called once per symbol in the loop, which could miss closed positions when checking per-symbol.

3. **Missing swap in profit**: Profit calculation didn't include swap fees when updating trade exit.

4. **Deal lookup logic**: The logic for finding closing deals needed improvement to properly match position tickets to deals.

## Solutions Implemented

### 1. Fixed Position Sync Logic

**Before**: 
- Called `_sync_positions_to_database(symbol=symbol)` once per symbol
- Only checked positions for that symbol when detecting closures

**After**:
- Called `_sync_positions_to_database(symbol=None)` once per iteration (only on first symbol)
- Checks ALL positions from MT5 when detecting closures
- Ensures no closed positions are missed

### 2. Fixed MT5 Deal History Lookup

**Before**:
```python
deals = mt5.history_deals_get(ticket=ticket)  # Wrong - ticket is for deals, not positions
```

**After**:
```python
from_date = datetime.now().timestamp() - 86400  # Last 24 hours
all_deals = mt5.history_deals_get(from_date, datetime.now().timestamp())

# Find deals where position_id matches the position ticket
for deal in reversed(all_deals):
    if deal.entry == mt5.DEAL_ENTRY_OUT and deal.position_id == ticket:
        closing_deal = deal
        break
```

### 3. Added Fallback Profit Calculation

If closing deal is not found, the code now:
- Uses position data from database (profit + swap)
- Updates trade exit with estimated values
- Logs a warning for investigation

### 4. Include Swap in Profit

**Before**: Only used `closing_deal.profit`

**After**: Uses `closing_deal.profit + closing_deal.swap` to include all fees

## Code Changes

### `main.py` - `_sync_positions_to_database()` method:

1. **Get ALL positions from MT5** (not filtered by symbol initially)
2. **Check ALL database positions** for closure (not just filtered ones)
3. **Correct deal lookup** using `position_id` instead of `ticket`
4. **Include swap** in profit calculation
5. **Fallback handling** if closing deal not found

### `main.py` - `run()` method:

Changed from:
```python
# Update positions in database for this symbol
self._sync_positions_to_database(symbol=symbol)
```

To:
```python
# Sync ALL positions to database (only once per iteration, not per symbol)
if symbol == self.symbols[0]:  # Only sync once on first symbol
    self._sync_positions_to_database(symbol=None)  # Sync all positions
```

## How Statistics Are Calculated

Statistics (win rate, total trades, profit factor, etc.) are calculated from the `trades` table using `get_trade_statistics()`:

- **Only counts trades with `exit_time IS NOT NULL`** (closed trades)
- Calculates:
  - `winning_trades`: COUNT where profit > 0
  - `losing_trades`: COUNT where profit < 0
  - `total_profit`: SUM(profit)
  - `win_rate`: (winning_trades / total_trades) * 100
  - `profit_factor`: avg_win / avg_loss

## Verification

After this fix:

1. **Closed positions are detected** when they disappear from MT5's active positions
2. **Trades are updated** with `exit_time`, `exit_price`, and final `profit` (including swap)
3. **Statistics update** because trades now have `exit_time IS NOT NULL`
4. **Win rate calculates correctly** based on winning vs losing closed trades

## Testing

To verify the fix is working:

1. Open a position and let it close (SL/TP or manually)
2. Check logs for: `"Position {ticket} closed. Exit price: {price}, Profit: {profit}"`
3. Check database: `SELECT * FROM trades WHERE exit_time IS NOT NULL`
4. Check dashboard: Win rate and total trades should update after position closes

## Notes

- Statistics only update for **closed trades** (this is by design)
- Open positions don't count toward win rate until they close
- Position closure detection happens every 60 seconds (check interval)
- If a position closes between checks, it will be detected on the next sync

