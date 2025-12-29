# Position Update Frequency

## Current Update Interval

**The bot checks and updates position values (including current price) every 60 seconds by default.**

This interval is configurable via `config/trading_rules.json`:
```json
{
  "check_interval_seconds": 60
}
```

## What Gets Updated

On each iteration (every 60 seconds), the bot:

1. **Fetches fresh position data from MT5** for each configured symbol
   - Gets current price (`price_current`)
   - Gets current profit/loss
   - Gets swap fees
   - Gets volume, entry price, SL, TP

2. **Syncs positions to database** via `_sync_positions_to_database()`
   - Updates `current_price` from MT5's `price_current`
   - Updates `profit` from MT5's real-time profit calculation
   - Updates `swap` fees
   - Detects closed positions (hit SL/TP)

3. **Checks for closed positions**
   - Compares active MT5 positions with database positions
   - If a position exists in DB but not in MT5, it's been closed
   - Updates trade history with exit price and profit

## Update Process Flow

```
Every 60 seconds:
  1. Main loop iteration starts
  2. Get account info
  3. For each symbol:
     a. Get positions from MT5 (real-time data)
     b. Call _sync_positions_to_database(symbol)
       - Updates current_price, profit, swap for all open positions
       - Checks for closed positions
     c. Get market data
     d. Calculate indicators
     e. Evaluate trading rules
     f. Execute trades if signals detected
  4. Update daily performance metrics (hourly)
  5. Sleep for 60 seconds
  6. Repeat
```

## Position Data Source

Position data comes directly from MT5's `mt5.positions_get()` function, which returns **real-time** position information including:
- `price_current`: Current market price for the position (updated by MT5)
- `profit`: Current unrealized profit/loss
- `swap`: Current swap fees
- `price_open`: Entry price (unchanged)
- `sl`, `tp`: Stop loss and take profit levels

**Note**: MT5 continuously updates `price_current` and `profit` on the broker's side. The bot just fetches these values every 60 seconds to update the database.

## Changing the Update Frequency

To update more frequently (e.g., every 30 seconds):

1. Edit `config/trading_rules.json`:
   ```json
   {
     "check_interval_seconds": 30
   }
   ```

2. Restart the bot

**Considerations**:
- **Lower interval (faster updates)**: 
  - ✅ More real-time position tracking
  - ✅ Faster response to market conditions
  - ❌ More API calls to MT5
  - ❌ More CPU usage
  - ❌ May not be necessary (MT5 updates internally)

- **Higher interval (slower updates)**:
  - ✅ Less CPU/API usage
  - ✅ Better for slower connections
  - ❌ Less frequent position updates
  - ❌ Slower response to signals

**Recommended**: 60 seconds is a good balance for most strategies. For scalping strategies, consider 30 seconds. For swing trading, 120-300 seconds may be sufficient.

## Real-Time vs. Update Frequency

**Important**: The bot's 60-second interval is for **checking** and **updating the database**. MT5 itself updates position values (current price, profit) **continuously** on the broker's side. The bot just fetches these values periodically to:
- Update its internal database
- Display on the dashboard
- Make trading decisions

When a position hits stop loss or take profit, MT5 closes it immediately. The bot will detect this closure on its next check (within 60 seconds).

## Dashboard Updates

The web dashboard polls the API every few seconds (typically 5-10 seconds) to display position information. The dashboard shows data from the database, which is updated every 60 seconds by the bot.

For real-time position monitoring, check your MT5 terminal directly, which shows live position data.

