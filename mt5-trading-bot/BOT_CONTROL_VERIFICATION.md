# Bot Start/Stop Button Verification

## ✅ Verified: Buttons DO Start/Stop main.py

### Start Button Implementation

The start button (`/api/bot/start`) does the following:

1. **Checks if bot is already running** - Prevents duplicate instances
2. **Locates main.py** - Finds `base_dir / 'main.py'` (where base_dir is the project root)
3. **Determines Python command**:
   - Windows: Tries `py`, then `python`, then `python3`
   - Linux/Mac: Tries `python3`, then `python`
4. **Starts the process** - Uses `subprocess.Popen([python_cmd, 'main.py'])`
5. **Stores process reference** - Saves process object and PID in `bot_status`

**Code location**: `src/api/app.py` lines 421-427

### Stop Button Implementation

The stop button (`/api/bot/stop`) does the following:

1. **Retrieves the process** - Gets the stored process object from `bot_status`
2. **Checks if running** - Uses `process.poll()` to check if still alive
3. **Sends termination signal** - Calls `process.terminate()` (sends SIGTERM)
4. **Waits for graceful shutdown** - Waits up to 10 seconds for the bot to shutdown cleanly
5. **Force kills if needed** - If graceful shutdown fails, uses `process.kill()`
6. **Cleans up** - Removes process reference from `bot_status`

**Code location**: `src/api/app.py` lines 483-502

### Graceful Shutdown in main.py

The bot handles termination signals gracefully:

- **Signal handlers** registered for SIGINT and SIGTERM (lines 110-111 in main.py)
- **signal_handler** method calls `self.stop()` which sets `self.running = False`
- **Cleanup** method disconnects from MT5 and updates final metrics

**Code location**: `main.py` lines 134-137, 565-587

## How to Verify It Works

### Test Start Button:

1. Open dashboard: http://localhost:5000
2. Click "Start Bot" button
3. Check logs - You should see:
   ```
   2025-12-29 XX:XX:XX - TradingBot - INFO - MT5 Algorithmic Trading Bot Starting...
   2025-12-29 XX:XX:XX - TradingBot - INFO - ✓ Connected to MT5 successfully
   ```
4. Check bot status - Should show "Bot Running: Running"

### Test Stop Button:

1. With bot running, click "Stop Bot" button
2. Check logs - You should see:
   ```
   2025-12-29 XX:XX:XX - TradingBot - INFO - Shutdown signal received. Stopping bot...
   2025-12-29 XX:XX:XX - TradingBot - INFO - Cleaning up...
   2025-12-29 XX:XX:XX - TradingBot - INFO - Disconnected from MT5
   2025-12-29 XX:XX:XX - TradingBot - INFO - Bot stopped.
   ```
3. Check bot status - Should show "Bot Running: Stopped"
4. Process should terminate (check with `tasklist` on Windows or `ps` on Linux)

## Verification Checklist

- ✅ Start button runs `python main.py` (or `py main.py` on Windows)
- ✅ Process is stored in `bot_status['process']`
- ✅ PID is tracked in `bot_status['pid']`
- ✅ Stop button sends termination signal to the process
- ✅ Bot handles SIGTERM gracefully via signal handlers
- ✅ Process cleanup happens on both graceful and forced termination
- ✅ Bot status updates correctly (running/stopped)

## Known Limitations

- If the dashboard server restarts, the process reference is lost (bot will keep running but dashboard won't know)
- Process stdout/stderr are captured but not displayed (can be viewed in bot's log files)
- On Windows, if Python process crashes, it may not be detected immediately

## Future Improvements

- Store process PID in database/file for persistence across dashboard restarts
- Stream bot logs to dashboard in real-time
- Add process health monitoring with automatic restart on crash

