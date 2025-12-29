# Total Profit Calculation Fix

## Issue
The dashboard was only showing profit from **closed trades**, not including **unrealized profit from open positions**. This caused the total profit to be inaccurate when there were open positions.

## Root Cause
The `/api/performance` endpoint was using `get_trade_statistics()` which only counts trades with `exit_time IS NOT NULL` (i.e., closed trades). Unrealized profit from open positions was not being included in the total.

## Solution
Modified `/api/performance` endpoint to:

1. **Get profit from closed trades** (existing functionality)
   - Uses `db.get_trade_statistics()` which sums profit from closed trades

2. **Get unrealized profit from open positions** (new functionality)
   - Fetches all open positions using `db.get_open_positions()`
   - Sums profit and swap fees from each open position
   - Calculates `total_unrealized = sum(profit + swap)`

3. **Combine both values**
   - `total_profit = closed_profit + total_unrealized`

## Changes Made

**File**: `src/api/app.py` - `get_performance()` function

```python
# Get unrealized profit from open positions
open_positions = db.get_open_positions(symbol=symbol)
unrealized_profit = sum(pos.get('profit', 0) or 0 for pos in open_positions)
unrealized_swap = sum(pos.get('swap', 0) or 0 for pos in open_positions)
total_unrealized = unrealized_profit + unrealized_swap

# Combine closed trades profit with open positions unrealized profit
closed_profit = stats.get('total_profit', 0) or 0
total_profit = closed_profit + total_unrealized

# Update total_profit to include unrealized profit
stats['total_profit'] = float(total_profit)
stats['closed_profit'] = float(closed_profit)  # For reference
stats['unrealized_profit'] = float(total_unrealized)  # For reference
```

## How It Works

### Data Flow:

1. **Position Updates** (every 60 seconds):
   - `_sync_positions_to_database()` fetches fresh position data from MT5
   - Updates `positions` table with current `profit` and `swap` values
   - These values come directly from MT5's `position.profit` and `position.swap`

2. **Profit Calculation** (on API request):
   - **Closed trades**: Sum of `profit` from `trades` table where `exit_time IS NOT NULL`
   - **Open positions**: Sum of `profit + swap` from `positions` table
   - **Total**: Combined value displayed on dashboard

### Position Profit Source:

The profit value in the `positions` table comes from MT5's real-time position data:
- `position.profit`: Current unrealized profit/loss (calculated by MT5)
- `position.swap`: Accumulated swap fees
- Updated every 60 seconds when `_sync_positions_to_database()` runs

## Verification

To verify the fix is working:

1. **Check with open positions**:
   - Open a position
   - Check dashboard total profit
   - Should include unrealized profit from open position

2. **Check after closing**:
   - Close the position
   - Total profit should update to include the closed trade profit

3. **Check API response**:
   - Call `/api/performance`
   - Response should include:
     - `statistics.total_profit`: Combined profit (closed + unrealized)
     - `statistics.closed_profit`: Profit from closed trades only
     - `statistics.unrealized_profit`: Profit from open positions only

## Notes

- **Swap fees** are included in unrealized profit calculation (as they affect total P&L)
- **Real-time updates**: Position profit is updated every 60 seconds (see `POSITION_UPDATE_FREQUENCY.md`)
- **MT5 accuracy**: Profit values come directly from MT5's position data, which is continuously updated by the broker

