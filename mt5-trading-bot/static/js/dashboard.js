// Dashboard JavaScript
const API_BASE = '/api';

// Chart instances
let dailyChart = null;
let profitChart = null;

// Update interval (5 seconds)
const UPDATE_INTERVAL = 5000;

// Symbol color mapping (centralized for consistency)
const SYMBOL_COLORS = {
    'XAUUSD': '#FFD700', // Gold
    'BTCUSD': '#F7931A', // Bitcoin orange
    'EURUSD': '#4A90E2', // Blue
    'GBPUSD': '#7ED321', // Green
    'USDJPY': '#BD10E0', // Purple
    'AUDUSD': '#FF6B6B', // Red
    'USDCAD': '#4ECDC4', // Teal
    'NZDUSD': '#FFE66D', // Yellow
    'USDCHF': '#95E1D3', // Mint
};

// Default color for unknown symbols
const DEFAULT_SYMBOL_COLOR = '#50E3C2';

// ==================== Formatting Functions ====================

/**
 * Format currency value
 */
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }).format(value || 0);
}

/**
 * Format percentage value
 */
function formatPercent(value) {
    return `${(value || 0).toFixed(2)}%`;
}

/**
 * Format date string
 */
function formatDate(dateString) {
    if (!dateString) return '-';
    try {
        const date = new Date(dateString);
        return date.toLocaleString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    } catch (e) {
        return dateString;
    }
}

/**
 * Get symbol color
 */
function getSymbolColor(symbol) {
    return SYMBOL_COLORS[symbol] || DEFAULT_SYMBOL_COLOR;
}

// ==================== API Functions ====================

/**
 * Fetch data from API endpoint
 */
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

function getApiHeaders() {
    const headers = { 'Content-Type': 'application/json' };
    const apiKey = localStorage.getItem('tradingBotApiKey');
    if (apiKey) {
        headers['X-API-Key'] = apiKey;
    }
    return headers;
}

function ensureApiKey() {
    const existingKey = localStorage.getItem('tradingBotApiKey');
    if (existingKey) return existingKey;

    const enteredKey = prompt('Enter Trading Bot API key:');
    if (enteredKey && enteredKey.trim()) {
        const trimmed = enteredKey.trim();
        localStorage.setItem('tradingBotApiKey', trimmed);
        return trimmed;
    }
    return null;
}

// ==================== Status Update Functions ====================

/**
 * Update bot status section
 */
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
        if (statusDot) statusDot.className = 'status-dot running';
        if (statusText) statusText.textContent = 'Bot Running';
    } else if (data.mt5_connected) {
        if (statusDot) statusDot.className = 'status-dot';
        if (statusText) statusText.textContent = 'Connected (Bot Stopped)';
    } else {
        if (statusDot) statusDot.className = 'status-dot disconnected';
        if (statusText) statusText.textContent = 'Disconnected';
    }

    // Update bot control buttons
    if (startBotBtn && stopBotBtn) {
        if (data.bot_running) {
            startBotBtn.style.display = 'none';
            stopBotBtn.style.display = 'inline-block';
        } else {
            startBotBtn.style.display = 'inline-block';
            stopBotBtn.style.display = 'none';
        }
    }

    // Update bot status section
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

// ==================== Bot Control Functions ====================

/**
 * Start the trading bot
 */
async function startBot() {
    const startBtn = document.getElementById('startBotBtn');
    if (!startBtn) return;
    
    startBtn.disabled = true;
    startBtn.textContent = 'Starting...';
    
    try {
        if (!ensureApiKey()) {
            showNotification('API key is required to start the bot.', 'error');
            startBtn.disabled = false;
            startBtn.textContent = '▶ Start Bot';
            return;
        }

        const response = await fetch(`${API_BASE}/bot/start`, {
            method: 'POST',
            headers: getApiHeaders()
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('Bot started successfully!', 'success');
            await updateStatus();
        } else {
            showNotification(`Failed to start bot: ${data.error || data.message}`, 'error');
            startBtn.disabled = false;
            startBtn.textContent = '▶ Start Bot';
        }
    } catch (error) {
        console.error('Error starting bot:', error);
        showNotification(`Error starting bot: ${error.message}`, 'error');
        startBtn.disabled = false;
        startBtn.textContent = '▶ Start Bot';
    }
}

/**
 * Stop the trading bot
 */
async function stopBot() {
    const stopBtn = document.getElementById('stopBotBtn');
    if (!stopBtn) return;
    
    stopBtn.disabled = true;
    stopBtn.textContent = 'Stopping...';
    
    if (!confirm('Are you sure you want to stop the trading bot?')) {
        stopBtn.disabled = false;
        stopBtn.textContent = '⏹ Stop Bot';
        return;
    }
    
    try {
        if (!ensureApiKey()) {
            showNotification('API key is required to stop the bot.', 'error');
            stopBtn.disabled = false;
            stopBtn.textContent = '⏹ Stop Bot';
            return;
        }

        const response = await fetch(`${API_BASE}/bot/stop`, {
            method: 'POST',
            headers: getApiHeaders()
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('Bot stopped successfully!', 'success');
            await updateStatus();
        } else {
            showNotification(`Failed to stop bot: ${data.error || data.message}`, 'error');
            stopBtn.disabled = false;
            stopBtn.textContent = '⏹ Stop Bot';
        }
    } catch (error) {
        console.error('Error stopping bot:', error);
        showNotification(`Error stopping bot: ${error.message}`, 'error');
        stopBtn.disabled = false;
        stopBtn.textContent = '⏹ Stop Bot';
    }
}

/**
 * Show notification (simple implementation, can be enhanced)
 */
function showNotification(message, type = 'info') {
    // Simple alert for now - can be replaced with a toast notification library
    if (type === 'success') {
        console.log('✅', message);
    } else if (type === 'error') {
        console.error('❌', message);
        alert(message);
    } else {
        console.log('ℹ️', message);
    }
}

// ==================== Performance Update Functions ====================

/**
 * Update performance metrics
 */
async function updatePerformance() {
    const data = await fetchAPI('/performance');
    if (!data) {
        console.warn('Failed to fetch performance data');
        return;
    }
    
    if (!data.statistics) {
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

    if (totalProfit) {
        totalProfit.textContent = formatCurrency(stats.total_profit || 0);
        totalProfit.className = `metric-value ${(stats.total_profit || 0) >= 0 ? 'positive' : 'negative'}`;
    }

    if (winRate) winRate.textContent = formatPercent(stats.win_rate || 0);
    if (totalTrades) totalTrades.textContent = stats.total_trades || 0;
    if (profitFactor) profitFactor.textContent = (stats.profit_factor || 0).toFixed(2);
    if (maxDrawdown) maxDrawdown.textContent = formatPercent(Math.abs(stats.max_drawdown_pct || 0));

    // Update charts
    if (data.daily_metrics && data.daily_metrics.length > 0) {
        updateDailyChart(data.daily_metrics);
    }

    if (data.statistics.total_trades > 0) {
        updateProfitChart(stats);
    }
}

// ==================== Symbols Badges ====================

/**
 * Update symbols badges display
 */
function updateSymbolsBadges(symbols) {
    const badgesContainer = document.getElementById('symbolsBadges');
    if (!badgesContainer) return;
    
    if (!symbols || symbols.length === 0) {
        badgesContainer.innerHTML = '<div style="padding: 10px; color: rgba(255,255,255,0.7);">No symbols configured</div>';
        return;
    }
    
    badgesContainer.innerHTML = symbols.map(symbol => {
        const color = getSymbolColor(symbol);
        return `
            <div class="symbol-badge" style="background: linear-gradient(135deg, ${color}dd, ${color}aa);">
                <span style="font-size: 1.3rem; margin-right: 8px;">●</span>
                <span>${symbol}</span>
            </div>
        `;
    }).join('');
}

// ==================== Positions Update Functions ====================

/**
 * Update positions table
 */
async function updatePositions() {
    const data = await fetchAPI('/positions');
    if (!data) return;

    const openPositions = document.getElementById('openPositions');
    if (openPositions) openPositions.textContent = data.count || 0;

    const tbody = document.getElementById('positionsBody');
    if (!tbody) return;

    if (data.positions && data.positions.length > 0) {
        // Group positions by symbol
        const symbolGroups = {};
        data.positions.forEach(pos => {
            if (!symbolGroups[pos.symbol]) {
                symbolGroups[pos.symbol] = [];
            }
            symbolGroups[pos.symbol].push(pos);
        });
        
        let html = '';
        Object.keys(symbolGroups).sort().forEach(symbol => {
            const positions = symbolGroups[symbol];
            const color = getSymbolColor(symbol);
            
            positions.forEach((pos, idx) => {
                if (idx === 0 && positions.length > 1) {
                    html += `
                        <tr style="background: ${color}15;">
                            <td colspan="10" style="padding: 12px; font-weight: 700; color: ${color}; border-bottom: 2px solid ${color}66;">
                                📊 ${symbol} (${positions.length} position${positions.length > 1 ? 's' : ''})
                            </td>
                        </tr>
                    `;
                }
                html += `
                    <tr>
                        <td>${pos.ticket}</td>
                        <td><strong style="color: ${color};">${pos.symbol}</strong></td>
                        <td>${pos.order_type}</td>
                        <td>${pos.volume}</td>
                        <td>${pos.entry_price ? pos.entry_price.toFixed(5) : '-'}</td>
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

// ==================== Trades Update Functions ====================

/**
 * Update trades table with pagination
 */
async function updateTrades(page = 1) {
    const data = await fetchAPI(`/trades?page=${page}&per_page=50`);
    if (!data) return;

    const tbody = document.getElementById('tradesBody');
    const tradesTable = document.getElementById('tradesTable');
    if (!tbody || !tradesTable) return;

    if (data.trades && data.trades.length > 0) {
        tbody.innerHTML = data.trades.map(trade => {
            const color = getSymbolColor(trade.symbol);
            return `
                <tr>
                    <td>${trade.ticket}</td>
                    <td><strong style="color: ${color};">${trade.symbol}</strong></td>
                    <td>${trade.order_type}</td>
                    <td>${trade.volume}</td>
                    <td>${trade.entry_price ? trade.entry_price.toFixed(5) : '-'}</td>
                    <td>${trade.exit_price ? trade.exit_price.toFixed(5) : '-'}</td>
                    <td class="${(trade.profit || 0) >= 0 ? 'positive' : 'negative'}">${formatCurrency(trade.profit || 0)}</td>
                    <td>${formatDate(trade.entry_time)}</td>
                    <td>${formatDate(trade.exit_time)}</td>
                </tr>
            `;
        }).join('');

        // Add pagination controls if there are multiple pages
        if (data.pagination && data.pagination.total_pages > 1) {
            addPaginationControls(tradesTable, data.pagination, updateTrades);
        } else {
            removePaginationControls(tradesTable);
        }
    } else {
        tbody.innerHTML = '<tr><td colspan="9" class="no-data">No trades yet</td></tr>';
        removePaginationControls(tradesTable);
    }
}

// ==================== Chart Update Functions ====================

/**
 * Add pagination controls to a table
 */
function addPaginationControls(tableElement, pagination, updateFunction) {
    // Remove existing pagination
    removePaginationControls(tableElement);

    const paginationDiv = document.createElement('div');
    paginationDiv.className = 'pagination-controls';
    paginationDiv.style.cssText = `
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 10px;
        margin: 15px 0;
        padding: 10px;
        background: rgba(255,255,255,0.05);
        border-radius: 8px;
    `;

    const { page, total_pages, has_prev, has_next } = pagination;

    // Previous button
    if (has_prev) {
        const prevBtn = document.createElement('button');
        prevBtn.textContent = '← Previous';
        prevBtn.className = 'btn btn-secondary';
        prevBtn.onclick = () => updateFunction(page - 1);
        paginationDiv.appendChild(prevBtn);
    }

    // Page info
    const pageInfo = document.createElement('span');
    pageInfo.textContent = `Page ${page} of ${total_pages}`;
    pageInfo.style.cssText = `
        color: rgba(255,255,255,0.8);
        font-weight: 500;
        margin: 0 15px;
    `;
    paginationDiv.appendChild(pageInfo);

    // Next button
    if (has_next) {
        const nextBtn = document.createElement('button');
        nextBtn.textContent = 'Next →';
        nextBtn.className = 'btn btn-secondary';
        nextBtn.onclick = () => updateFunction(page + 1);
        paginationDiv.appendChild(nextBtn);
    }

    // Insert after the table
    tableElement.parentNode.insertBefore(paginationDiv, tableElement.nextSibling);
}

/**
 * Remove pagination controls from a table
 */
function removePaginationControls(tableElement) {
    const existingPagination = tableElement.parentNode.querySelector('.pagination-controls');
    if (existingPagination) {
        existingPagination.remove();
    }
}

/**
 * Update daily performance chart
 */
function updateDailyChart(dailyMetrics) {
    const ctx = document.getElementById('dailyChart');
    if (!ctx || !dailyMetrics || dailyMetrics.length === 0) return;

    const labels = dailyMetrics.map(m => {
        if (!m.date) return 'Unknown';
        try {
            const date = m.date instanceof Date ? m.date : new Date(m.date);
            return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
        } catch (e) {
            return m.date;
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
                    fill: true,
                    yAxisID: 'y'
                },
                {
                    label: 'Balance',
                    data: balanceData,
                    borderColor: 'rgb(102, 126, 234)',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    tension: 0.4,
                    fill: true,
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
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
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

/**
 * Update profit distribution chart
 */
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
                borderWidth: 3,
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
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = total > 0 ? ((context.parsed / total) * 100).toFixed(1) : 0;
                            return `${context.label}: ${context.parsed} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// ==================== Main Update Function ====================

/**
 * Update all dashboard data
 */
async function updateDashboard() {
    try {
        await Promise.all([
            updateStatus(),
            updatePerformance(),
            updatePositions(),
            updateTrades()
        ]);
    } catch (error) {
        console.error('Error updating dashboard:', error);
    }
}

// ==================== Initialization ====================

/**
 * Initialize dashboard
 */
async function initDashboard() {
    console.log('🚀 Initializing dashboard...');
    
    try {
        // Initial load
        await updateDashboard();

        // Set up periodic updates
        setInterval(updateDashboard, UPDATE_INTERVAL);

        console.log(`✅ Dashboard initialized. Updating every ${UPDATE_INTERVAL / 1000} seconds`);
    } catch (error) {
        console.error('❌ Error initializing dashboard:', error);
    }
}

// Start when page loads
window.addEventListener('load', initDashboard);
