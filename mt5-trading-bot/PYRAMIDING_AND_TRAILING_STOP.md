# Pyramiding and Trailing Stop Loss Features

## Overview

The bot now supports two advanced trading features:
1. **Pyramiding** - Adding to winning positions to maximize profits
2. **Trailing Stop Loss** - Dynamically adjusting stop loss to lock in profits as price moves favorably

## Configuration

Both features are configured in `config/trading_rules.json`:

### Pyramiding Configuration

```json
"pyramiding": {
  "enabled": true,
  "min_profit_pips": 30,
  "max_additions": 2,
  "addition_size_pct": 0.5,
  "min_price_move_pips": 20
}
```

**Parameters:**
- `enabled`: Enable/disable pyramiding (default: `false`)
- `min_profit_pips`: Minimum profit in pips before adding to position (default: `30`)
- `max_additions`: Maximum number of additions allowed per position (default: `2`)
- `addition_size_pct`: Size of addition as percentage of current position (default: `0.5` = 50%)
- `min_price_move_pips`: Minimum price movement from entry before adding (default: `20`)

### Trailing Stop Loss Configuration

```json
"trailing_stop": {
  "enabled": true,
  "trailing_pips": 30,
  "activation_pips": 20,
  "step_pips": 5
}
```

**Parameters:**
- `enabled`: Enable/disable trailing stop (default: `false`)
- `trailing_pips`: Distance in pips to maintain from current price (default: `30`)
- `activation_pips`: Profit in pips needed before trailing stop activates (default: `20`)
- `step_pips`: Minimum price movement before updating stop loss (default: `5`)

## How Pyramiding Works

### Process Flow

1. **Check Conditions**: 
   - Position must be profitable by at least `min_profit_pips`
   - Price must have moved by at least `min_price_move_pips` from entry
   - Current trading signal must match position direction (buy signal for long, sell signal for short)
   - Position must not have exceeded `max_additions` limit

2. **Calculate Addition Size**:
   - Calculates addition as `current_volume × addition_size_pct`
   - Validates against risk limits (max position size)
   - Rounds to valid volume step size

3. **Execute Addition**:
   - Places new order in same direction as existing position
   - Tracks addition count for the position
   - Logs addition to database

### Risk Management

- **Max Position Size**: Checks that total position size (current + addition) doesn't exceed `max_position_size` limit
- **Max Additions**: Tracks additions per position to prevent exceeding `max_additions`
- **Signal Validation**: Only adds when trading signal confirms position direction

### Example

If you have:
- A position of 0.10 lots
- `addition_size_pct`: 0.5 (50%)
- `max_additions`: 2

The bot will:
1. First addition: Add 0.05 lots (50% of 0.10) → Total: 0.15 lots
2. Second addition: Add 0.075 lots (50% of 0.15) → Total: 0.225 lots
3. No more additions (max_additions = 2 reached)

## How Trailing Stop Works

### Process Flow

1. **Check Activation**:
   - Position must be in profit by at least `activation_pips`
   - Only processes positions that meet activation threshold

2. **Calculate New Stop Loss**:
   - **For BUY positions**: `new_sl = current_price - trailing_pips`
   - **For SELL positions**: `new_sl = current_price + trailing_pips`

3. **Update Condition**:
   - Stop loss only moves in favorable direction (up for longs, down for shorts)
   - Only updates if movement exceeds `step_pips` threshold
   - Prevents excessive updates and broker fees

### Example

**BUY Position:**
- Entry: 1.1000
- Current price: 1.1030 (30 pips profit)
- Trailing stop: 30 pips
- Activation: 20 pips ✓ (30 > 20)

**Result:**
- New SL: 1.1030 - 0.0030 = 1.1000 (break-even)
- If price moves to 1.1050, SL moves to 1.1020 (20 pips locked in)
- If price moves to 1.1070, SL moves to 1.1040 (40 pips locked in)

## Integration with Trading Loop

Both features are integrated into the main trading loop:

```
For each symbol:
  1. Get positions
  2. Evaluate trading signals
  3. Update trailing stops (if enabled) ← Runs every iteration
  4. Handle pyramiding (if enabled) ← Runs when conditions met
  5. Execute new trades based on signals
  6. Repeat
```

### Timing

- **Trailing Stops**: Checked and updated every iteration (every 60 seconds by default)
- **Pyramiding**: Checked every iteration, but only executes when conditions are met

## Best Practices

### Pyramiding

1. **Conservative Settings**:
   - Start with `max_additions: 1` to test
   - Use smaller `addition_size_pct` (0.3-0.5) for less risk
   - Set higher `min_profit_pips` to ensure strong trends

2. **Risk Management**:
   - Monitor total position size to avoid over-leverage
   - Consider reducing `max_position_size` if pyramiding is enabled
   - Use smaller `max_risk_per_trade` to account for additions

3. **Trend Following**:
   - Works best in strong trending markets
   - Ensure your trading rules confirm trend direction
   - Monitor correlation between additions and performance

### Trailing Stop

1. **Setting Distance**:
   - Wider trailing stops (40-60 pips) for volatile instruments
   - Tighter trailing stops (20-30 pips) for less volatile instruments
   - Consider Average True Range (ATR) for dynamic sizing

2. **Activation Threshold**:
   - Set `activation_pips` below `trailing_pips` to avoid early activation
   - Use `activation_pips` equal to `stop_loss_pips` for break-even activation
   - Higher activation = more protection but later activation

3. **Step Size**:
   - Larger `step_pips` reduces update frequency (saves fees)
   - Smaller `step_pips` provides more granular protection
   - Balance between protection and cost

## Disabling Features

To disable either feature, set `enabled: false` in the configuration:

```json
"pyramiding": {
  "enabled": false
},
"trailing_stop": {
  "enabled": false
}
```

## Logging

Both features log their actions:

**Pyramiding:**
```
📈 Pyramiding: Added 0.05 lots to EURUSD position (ticket 12345, addition #1)
```

**Trailing Stop:**
```
📍 Trailing stop updated for EURUSD (ticket 12345): SL moved to 1.1020
```

## Notes

- Both features work independently - you can enable one, both, or neither
- Pyramiding adds new positions (new tickets) rather than modifying existing ones
- Trailing stop uses MT5's `TRADE_ACTION_SLTP` to modify existing positions
- Position additions are tracked per ticket and cleaned up when positions close
- All risk management rules still apply to additions

