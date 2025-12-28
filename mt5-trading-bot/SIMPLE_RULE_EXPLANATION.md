# Simple Trading Rule for Testing

## The Rule: Simple Price vs Moving Average

I've configured the bot to use the **SIMPLEST POSSIBLE** trading rule for testing:

### How It Works:
- **BUY** when: Price crosses **ABOVE** the 20-period Simple Moving Average (SMA)
- **SELL** when: Price crosses **BELOW** the 20-period Simple Moving Average (SMA)

### Why This Is Simple:
1. ✅ Only one indicator (SMA)
2. ✅ Clear logic (price above/below MA)
3. ✅ Easy to understand
4. ✅ Will generate trades regularly
5. ✅ Good for testing position opening/closing

### How to Test:

1. **Start the bot**:
   ```powershell
   py main.py
   ```

2. **Watch the logs** - You'll see:
   ```
   XAUUSD - Signal evaluation: Simple MA: Price (2650.50) crossed above SMA_20 (2650.30)
   XAUUSD - Opening BUY position...
   ```

3. **Check positions** - The bot will:
   - Open a BUY position when price crosses above SMA
   - Close BUY and open SELL when price crosses below SMA
   - Close SELL and open BUY when price crosses above SMA again

### Risk Settings (for safety):
- **Stop Loss**: 50 pips
- **Take Profit**: 100 pips
- **Max Risk per Trade**: 2% of account
- **Max Open Positions**: 2 (one per symbol)

### To Use a Different Rule Later:

Edit `config/trading_rules.json` and change the rule name. Available simple rules:
- `Simple_Price_MA` - Price vs Moving Average (current, simplest)
- `RSI_Oversold_Overbought` - RSI below 30 = buy, above 70 = sell
- `MA_Crossover` - Fast MA crosses Slow MA

For now, stick with `Simple_Price_MA` - it's the easiest to test and understand!

