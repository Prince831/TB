// Dashboard JavaScript
const API_BASE = '/api';

// Chart instances
let dailyChart = null;
let profitChart = null;

// Update interval (5 seconds)
const UPDATE_INTERVAL = 5000;

// Format currency
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 2
    }).format(value);
}

// Format percentage
function formatPercent(value) {
    return `${value.toFixed(2)}%`;
}

// Format date
function formatDate(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleString();
}

// Fetch API data
async function fetchAPI(endpoint) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error(`Error fetching ${endpoint}:`, error);
        return null;
    }
}

// Update bot status
async function updateStatus() {
    const data = await fetchAPI('/status');
    if (!data) return;

    const statusDot = document.querySelector('.status-dot');
    const statusText = document.getElementById('statusText');
    const botRunning = document.getElementById('botRunning');
    const mt5Connected = document.getElementById('mt5Connected');
    const botSymbol = document.getElementById('botSymbol');
    const botTimeframe = document.getElementById('botTimeframe');
    const accountBalance = document.getElementById('accountBalance');
    const lastUpdate = document.getElementById('lastUpdate');
    const startBotBtn = document.getElementById('startBotBtn');
    const stopBotBtn = document.getElementById('stopBotBtn');

    // Update status indicator
    if (data.mt5_connected && data.bot_running) {
        statusDot.className = 'status-dot running';
        statusText.textContent = 'Bot Running';
    } else if (data.mt5_connected) {
        statusDot.className = 'status-dot';
        statusText.textContent = 'Connected (Bot Stopped)';
    } else {
        statusDot.className = 'status-dot disconnected';
        statusText.textContent = 'Disconnected';
    }

    // Update bot control buttons
    if (data.bot_running) {
        startBotBtn.style.display = 'none';
        stopBotBtn.style.display = 'inline-block';
    } else {
        startBotBtn.style.display = 'inline-block';
        stopBotBtn.style.display = 'none';
    }

    // Update bot status section (if elements exist)
    if (botRunning) {
        botRunning.textContent = data.bot_running ? 'Running' : 'Stopped';
        botRunning.className = `status-value ${data.bot_running ? 'running' : 'stopped'}`;
    }

    if (mt5Connected) {
        mt5Connected.textContent = data.mt5_connected ? 'Connected' : 'Disconnected';
        mt5Connected.className = `status-value ${data.mt5_connected ? 'connected' : 'disconnected'}`;
    }

    // Display symbols (support multiple symbols)
    if (botSymbol) {
        const symbolLabel = document.getElementById('symbolLabel');
        if (data.symbols && data.symbols.length > 1) {
            botSymbol.textContent = data.symbols.join(', ') || data.symbol || '-';
            if (symbolLabel) symbolLabel.textContent = 'Symbols:';
        } else {
            botSymbol.textContent = data.symbol || '-';
            if (symbolLabel) symbolLabel.textContent = 'Symbol:';
        }
    }
    if (botTimeframe) botTimeframe.textContent = data.timeframe || '-';
    
    // Update symbols badges section
    updateSymbolsBadges(data.symbols || [data.symbol || 'EURUSD']);

    if (accountBalance) {
        if (data.account_info) {
            accountBalance.textContent = formatCurrency(data.account_info.balance || 0);
        } else {
            accountBalance.textContent = '-';
        }
    }

    if (lastUpdate) {
        lastUpdate.textContent = data.last_update ? formatDate(data.last_update) : formatDate(data.timestamp);
    }
}

// Start bot
async function startBot() {
    const startBtn = document.getElementById('startBotBtn');
    startBtn.disabled = true;
    startBtn.textContent = 'Starting...';
    
    try {
        const response = await fetch(`${API_BASE}/bot/start`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert('Bot started successfully!');
            // Refresh status
            await updateStatus();
        } else {
            alert(`Failed to start bot: ${data.error || data.message}`);
            startBtn.disabled = false;
            startBtn.textContent = '▶ Start Bot';
        }
    } catch (error) {
        console.error('Error starting bot:', error);
        alert(`Error starting bot: ${error.message}`);
        startBtn.disabled = false;
        startBtn.textContent = '▶ Start Bot';
    }
}

// Stop bot
async function stopBot() {
    const stopBtn = document.getElementById('stopBotBtn');
    stopBtn.disabled = true;
    stopBtn.textContent = 'Stopping...';
    
    if (!confirm('Are you sure you want to stop the trading bot?')) {
        stopBtn.disabled = false;
        stopBtn.textContent = '⏹ Stop Bot';
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/bot/stop`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert('Bot stopped successfully!');
            // Refresh status
            await updateStatus();
        } else {
            alert(`Failed to stop bot: ${data.error || data.message}`);
            stopBtn.disabled = false;
            stopBtn.textContent = '⏹ Stop Bot';
        }
    } catch (error) {
        console.error('Error stopping bot:', error);
        alert(`Error stopping bot: ${error.message}`);
        stopBtn.disabled = false;
        stopBtn.textContent = '⏹ Stop Bot';
    }
}

// Update performance metrics
async function updatePerformance() {
    const data = await fetchAPI('/performance');
    if (!data) {
        console.warn('Failed to fetch performance data');
        return;
    }
    if (!data.statistics) {
        // Initialize empty statistics if not available
        data.statistics = {
            total_profit: 0,
            win_rate: 0,
            total_trades: 0,
            winning_trades: 0,
            losing_trades: 0,
            profit_factor: 0,
            max_drawdown_pct: 0
        };
    }

    const stats = data.statistics;

    // Update metric cards
    const totalProfit = document.getElementById('totalProfit');
    const winRate = document.getElementById('winRate');
    const totalTrades = document.getElementById('totalTrades');
    const profitFactor = document.getElementById('profitFactor');
    const maxDrawdown = document.getElementById('maxDrawdown');

    totalProfit.textContent = formatCurrency(stats.total_profit || 0);
    totalProfit.className = `metric-value ${(stats.total_profit || 0) >= 0 ? 'positive' : 'negative'}`;

    winRate.textContent = formatPercent(stats.win_rate || 0);
    totalTrades.textContent = stats.total_trades || 0;
    profitFactor.textContent = (stats.profit_factor || 0).toFixed(2);
    maxDrawdown.textContent = formatPercent(Math.abs(stats.max_drawdown_pct || 0));

    // Update daily performance chart
    if (data.daily_metrics && data.daily_metrics.length > 0) {
        updateDailyChart(data.daily_metrics);
    }

    // Update profit distribution chart
    if (data.statistics.total_trades > 0) {
        updateProfitChart(stats);
    }
}

// Update symbols badges display
function updateSymbolsBadges(symbols) {
    const badgesContainer = document.getElementById('symbolsBadges');
    if (!badgesContainer) return;
    
    if (!symbols || symbols.length === 0) {
        badgesContainer.innerHTML = '<div style="padding: 10px; color: #888;">No symbols configured</div>';
        return;
    }
    
    // Color coding for different symbols
    const symbolColors = {
        'XAUUSD': '#FFD700', // Gold
        'BTCUSD': '#F7931A', // Bitcoin orange
        'EURUSD': '#4A90E2', // Blue
        'GBPUSD': '#7ED321', // Green
        'USDJPY': '#BD10E0', // Purple
    };
    
    badgesContainer.innerHTML = symbols.map(symbol => {
        const color = symbolColors[symbol] || '#50E3C2';
        return `
            <div style="
                background: linear-gradient(135deg, ${color}22, ${color}11);
                border: 2px solid ${color};
                color: ${color};
                padding: 12px 20px;
                border-radius: 8px;
                font-weight: 600;
                font-size: 1.1rem;
                display: flex;
                align-items: center;
                gap: 8px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.2);
            ">
                <span style="font-size: 1.3rem;">●</span>
                <span>${symbol}</span>
            </div>
        `;
    }).join('');
}

// Update positions
async function updatePositions() {
    const data = await fetchAPI('/positions');
    if (!data) return;

    const openPositions = document.getElementById('openPositions');
    openPositions.textContent = data.count || 0;

    const tbody = document.getElementById('positionsBody');
    if (data.positions && data.positions.length > 0) {
        // Group positions by symbol for better visibility
        const symbolGroups = {};
        data.positions.forEach(pos => {
            if (!symbolGroups[pos.symbol]) {
                symbolGroups[pos.symbol] = [];
            }
            symbolGroups[pos.symbol].push(pos);
        });
        
        // Color code symbols
        const symbolColors = {
            'XAUUSD': '#FFD700',
            'BTCUSD': '#F7931A',
            'EURUSD': '#4A90E2',
            'GBPUSD': '#7ED321',
            'USDJPY': '#BD10E0',
        };
        
        let html = '';
        Object.keys(symbolGroups).sort().forEach(symbol => {
            const positions = symbolGroups[symbol];
            const color = symbolColors[symbol] || '#50E3C2';
            
            positions.forEach((pos, idx) => {
                if (idx === 0 && positions.length > 1) {
                    // Add a visual separator for first position in group
                    html += `<tr style="background: ${color}08;"><td colspan="10" style="padding: 8px; font-weight: 600; color: ${color}; border-bottom: 2px solid ${color}33;">📊 ${symbol} (${positions.length} position${positions.length > 1 ? 's' : ''})</td></tr>`;
                }
                html += `
                    <tr>
                        <td>${pos.ticket}</td>
                        <td><strong style="color: ${color};">${pos.symbol}</strong></td>
                        <td>${pos.order_type}</td>
                        <td>${pos.volume}</td>
                        <td>${pos.entry_price.toFixed(5)}</td>
                        <td>${pos.current_price ? pos.current_price.toFixed(5) : '-'}</td>
                        <td class="${(pos.profit || 0) >= 0 ? 'positive' : 'negative'}">${formatCurrency(pos.profit || 0)}</td>
                        <td>${pos.stop_loss ? pos.stop_loss.toFixed(5) : '-'}</td>
                        <td>${pos.take_profit ? pos.take_profit.toFixed(5) : '-'}</td>
                        <td>${formatDate(pos.entry_time)}</td>
                    </tr>
                `;
            });
        });
        
        tbody.innerHTML = html;
    } else {
        tbody.innerHTML = '<tr><td colspan="10" class="no-data">No open positions</td></tr>';
    }
}

// Update trades
async function updateTrades() {
    const data = await fetchAPI('/trades?limit=50');
    if (!data) return;

    const tbody = document.getElementById('tradesBody');
    if (data.trades && data.trades.length > 0) {
        // Color code symbols
        const symbolColors = {
            'XAUUSD': '#FFD700',
            'BTCUSD': '#F7931A',
            'EURUSD': '#4A90E2',
            'GBPUSD': '#7ED321',
            'USDJPY': '#BD10E0',
        };
        
        tbody.innerHTML = data.trades.map(trade => {
            const color = symbolColors[trade.symbol] || '#50E3C2';
            return `
                <tr>
                    <td>${trade.ticket}</td>
                    <td><strong style="color: ${color};">${trade.symbol}</strong></td>
                    <td>${trade.order_type}</td>
                    <td>${trade.volume}</td>
                    <td>${trade.entry_price.toFixed(5)}</td>
                    <td>${trade.exit_price ? trade.exit_price.toFixed(5) : '-'}</td>
                    <td class="${(trade.profit || 0) >= 0 ? 'positive' : 'negative'}">${formatCurrency(trade.profit || 0)}</td>
                    <td>${formatDate(trade.entry_time)}</td>
                    <td>${formatDate(trade.exit_time)}</td>
                </tr>
            `;
        }).join('');
    } else {
        tbody.innerHTML = '<tr><td colspan="9" class="no-data">No trades yet</td></tr>';
    }
}

// Update daily performance chart
function updateDailyChart(dailyMetrics) {
    const ctx = document.getElementById('dailyChart');
    if (!ctx) return;
    
    if (!dailyMetrics || dailyMetrics.length === 0) {
        return;
    }

    const labels = dailyMetrics.map(m => {
        if (!m.date) return 'Unknown';
        try {
            // Handle both string dates and ISO format
            const date = m.date instanceof Date ? m.date : new Date(m.date);
            return date.toLocaleDateString();
        } catch (e) {
            return m.date; // Return as-is if parsing fails
        }
    }).reverse();

    const profitData = dailyMetrics.map(m => m.total_profit || 0).reverse();
    const balanceData = dailyMetrics.map(m => m.ending_balance || 0).reverse();

    if (dailyChart) {
        dailyChart.destroy();
    }

    dailyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Daily Profit',
                    data: profitData,
                    borderColor: 'rgb(16, 185, 129)',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    tension: 0.4,
                    yAxisID: 'y'
                },
                {
                    label: 'Balance',
                    data: balanceData,
                    borderColor: 'rgb(102, 126, 234)',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    tension: 0.4,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Daily Profit ($)'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Balance ($)'
                    },
                    grid: {
                        drawOnChartArea: false
                    }
                }
            }
        }
    });
}

// Update profit distribution chart
function updateProfitChart(stats) {
    const ctx = document.getElementById('profitChart');
    if (!ctx) return;

    const labels = ['Winning Trades', 'Losing Trades'];
    const data = [
        stats.winning_trades || 0,
        stats.losing_trades || 0
    ];
    const colors = ['rgb(16, 185, 129)', 'rgb(239, 68, 68)'];

    if (profitChart) {
        profitChart.destroy();
    }

    profitChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors,
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    position: 'bottom'
                }
            }
        }
    });
}

// Main update function
async function updateDashboard() {
    await Promise.all([
        updateStatus(),
        updatePerformance(),
        updatePositions(),
        updateTrades()
    ]);
}

// Initialize dashboard
async function initDashboard() {
    console.log('Initializing dashboard...');
    
    // Initial load
    await updateDashboard();

    // Set up periodic updates
    setInterval(updateDashboard, UPDATE_INTERVAL);

    console.log('Dashboard initialized. Updating every', UPDATE_INTERVAL / 1000, 'seconds');
}

// Start when page loads
window.addEventListener('load', initDashboard);

