"""
Rule Engine
Evaluates trading rules and generates signals
"""
import json
from datetime import datetime
from typing import Dict, List, Optional
import pandas as pd


class RuleEngine:
    """Evaluates trading rules and generates signals"""
    
    def __init__(self, rules_config: Dict):
        self.rules_config = rules_config
        self.rules = rules_config.get('rules', [])
        self.trading_hours = rules_config.get('trading_hours', {})
    
    def load_rules(self, config_path: str) -> Dict:
        """Load rules from configuration file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Rules config file not found: {config_path}")
            return {}
    
    def check_trading_hours(self) -> bool:
        """Check if current time is within trading hours"""
        if not self.trading_hours.get('enabled', False):
            return True
        
        current_hour = datetime.now().hour
        start_hour = self.trading_hours.get('start_hour', 0)
        end_hour = self.trading_hours.get('end_hour', 23)
        
        return start_hour <= current_hour < end_hour
    
    def evaluate_technical_rule(self, rule: Dict, market_data: pd.DataFrame) -> Dict:
        """Evaluate technical analysis rules"""
        rule_name = rule.get('name', '')
        params = rule.get('params', {})
        
        if market_data.empty:
            return {'triggered': False, 'action': None, 'reason': 'No market data'}
        
        latest = market_data.iloc[-1]
        prev = market_data.iloc[-2] if len(market_data) > 1 else latest
        
        # Moving Average Crossover
        if rule_name == 'MA_Crossover':
            fast_period = params.get('fast_period', 20)
            slow_period = params.get('slow_period', 50)
            
            fast_col = f'SMA_{fast_period}' if f'SMA_{fast_period}' in market_data.columns else 'SMA_20'
            slow_col = f'SMA_{slow_period}' if f'SMA_{slow_period}' in market_data.columns else 'SMA_50'
            
            if fast_col in market_data.columns and slow_col in market_data.columns:
                # Bullish crossover
                if pd.notna(latest[fast_col]) and pd.notna(latest[slow_col]):
                    if latest[fast_col] > latest[slow_col] and prev[fast_col] <= prev[slow_col]:
                        return {
                            'triggered': True,
                            'action': 'buy',
                            'reason': f'MA Crossover: {fast_period} crossed above {slow_period}'
                        }
                    # Bearish crossover
                    elif latest[fast_col] < latest[slow_col] and prev[fast_col] >= prev[slow_col]:
                        return {
                            'triggered': True,
                            'action': 'sell',
                            'reason': f'MA Crossover: {fast_period} crossed below {slow_period}'
                        }
        
        # RSI Oversold/Overbought
        elif rule_name == 'RSI_Oversold_Overbought':
            period = params.get('period', 14)
            oversold = params.get('oversold', 30)
            overbought = params.get('overbought', 70)
            
            rsi_col = 'RSI' if 'RSI' in market_data.columns else None
            
            if rsi_col and pd.notna(latest[rsi_col]):
                rsi_value = latest[rsi_col]
                prev_rsi = prev[rsi_col] if pd.notna(prev[rsi_col]) else rsi_value
                
                # Oversold - buy signal
                if rsi_value < oversold and prev_rsi >= oversold:
                    return {
                        'triggered': True,
                        'action': 'buy',
                        'reason': f'RSI Oversold: {rsi_value:.2f} < {oversold}'
                    }
                # Overbought - sell signal
                elif rsi_value > overbought and prev_rsi <= overbought:
                    return {
                        'triggered': True,
                        'action': 'sell',
                        'reason': f'RSI Overbought: {rsi_value:.2f} > {overbought}'
                    }
        
        # MACD Crossover
        elif rule_name == 'MACD_Crossover':
            if 'MACD' in market_data.columns and 'MACD_Signal' in market_data.columns:
                if pd.notna(latest['MACD']) and pd.notna(latest['MACD_Signal']):
                    # Bullish crossover
                    if latest['MACD'] > latest['MACD_Signal'] and prev['MACD'] <= prev['MACD_Signal']:
                        return {
                            'triggered': True,
                            'action': 'buy',
                            'reason': 'MACD Crossover: MACD crossed above Signal'
                        }
                    # Bearish crossover
                    elif latest['MACD'] < latest['MACD_Signal'] and prev['MACD'] >= prev['MACD_Signal']:
                        return {
                            'triggered': True,
                            'action': 'sell',
                            'reason': 'MACD Crossover: MACD crossed below Signal'
                        }
        
        # Bollinger Bands
        elif rule_name == 'Bollinger_Bands':
            if 'BB_Upper' in market_data.columns and 'BB_Lower' in market_data.columns:
                price = latest['close']
                upper = latest['BB_Upper']
                lower = latest['BB_Lower']
                
                if pd.notna(upper) and pd.notna(lower):
                    # Price touches lower band - buy
                    if price <= lower:
                        return {
                            'triggered': True,
                            'action': 'buy',
                            'reason': 'Bollinger Bands: Price touched lower band'
                        }
                    # Price touches upper band - sell
                    elif price >= upper:
                        return {
                            'triggered': True,
                            'action': 'sell',
                            'reason': 'Bollinger Bands: Price touched upper band'
                        }
        
        # Simple Price vs Moving Average (EASIEST RULE FOR TESTING)
        # SIMPLIFIED: Triggers when price is above/below MA (not just on crossovers)
        # This makes it much easier to test - will trigger immediately if price is above/below MA
        elif rule_name == 'Simple_Price_MA':
            ma_period = params.get('ma_period', 20)
            ma_col = f'SMA_{ma_period}' if f'SMA_{ma_period}' in market_data.columns else 'SMA_20'
            
            if ma_col in market_data.columns:
                price = latest['close']
                ma_value = latest[ma_col]
                
                if pd.notna(ma_value):
                    # SIMPLIFIED VERSION: Just check if price is above or below MA
                    # This triggers more easily for testing (not just on crossovers)
                    if price > ma_value:
                        return {
                            'triggered': True,
                            'action': 'buy',
                            'reason': f'Simple MA: Price ({price:.2f}) is above SMA_{ma_period} ({ma_value:.2f})'
                        }
                    elif price < ma_value:
                        return {
                            'triggered': True,
                            'action': 'sell',
                            'reason': f'Simple MA: Price ({price:.2f}) is below SMA_{ma_period} ({ma_value:.2f})'
                        }
        
        return {'triggered': False, 'action': None, 'reason': 'Rule not triggered'}
    
    def evaluate_risk_rule(self, rule: Dict, account_info: Dict, positions: List) -> Dict:
        """Evaluate risk management rules"""
        rule_name = rule.get('name', '')
        
        if rule_name == 'Daily_Loss_Limit':
            balance = account_info.get('balance', 0)
            profit = account_info.get('profit', 0)
            
            if balance > 0 and profit < 0:
                daily_loss_pct = abs(profit) / balance
                max_daily_loss = self.rules_config.get('max_daily_loss', 0.05)
                
                if daily_loss_pct >= max_daily_loss:
                    return {
                        'triggered': True,
                        'action': 'close_all',
                        'reason': f'Daily loss limit reached: {daily_loss_pct:.2%}'
                    }
        
        elif rule_name == 'Max_Positions':
            max_positions = self.rules_config.get('max_open_positions', 3)
            if len(positions) >= max_positions:
                return {
                    'triggered': True,
                    'action': 'hold',
                    'reason': f'Maximum positions reached: {len(positions)}'
                }
        
        return {'triggered': False, 'action': None, 'reason': 'Rule not triggered'}
    
    def evaluate_time_rule(self, rule: Dict) -> Dict:
        """Evaluate time-based rules"""
        if not self.check_trading_hours():
            return {
                'triggered': True,
                'action': 'hold',
                'reason': 'Outside trading hours'
            }
        
        return {'triggered': False, 'action': None, 'reason': 'Rule not triggered'}
    
    def evaluate_rules(self, market_data: pd.DataFrame, account_info: Dict, 
                       current_positions: List) -> Dict:
        """Evaluate all trading rules and generate signals
        
        Now supports multiple simultaneous rules. Rules are evaluated in order,
        and all triggered rules contribute to the final signal. Priority:
        1. close_all (highest priority - overrides everything)
        2. hold (blocks trading)
        3. buy/sell signals (can combine if multiple rules trigger)
        """
        signals = {
            'buy': False,
            'sell': False,
            'close_all': False,
            'hold': False,
            'reason': '',
            'reasons': [],  # Track all triggered rules
            'rules_triggered': []  # List of all triggered rule names
        }
        
        # Check trading hours first
        if not self.check_trading_hours():
            signals['hold'] = True
            signals['reason'] = 'Outside trading hours'
            signals['reasons'].append('Outside trading hours')
            return signals
        
        # Evaluate each rule and collect all triggers
        triggered_rules = []
        
        for rule in self.rules:
            if not rule.get('enabled', True):
                continue
            
            rule_type = rule.get('type', '')
            result = None
            
            if rule_type == 'technical':
                result = self.evaluate_technical_rule(rule, market_data)
            elif rule_type == 'risk':
                result = self.evaluate_risk_rule(rule, account_info, current_positions)
            elif rule_type == 'time':
                result = self.evaluate_time_rule(rule)
            
            if result and result.get('triggered', False):
                action = result.get('action')
                reason = result.get('reason', '')
                rule_name = rule.get('name', 'Unknown')
                
                triggered_rules.append({
                    'name': rule_name,
                    'action': action,
                    'reason': reason
                })
        
        # Process triggered rules - apply priority logic
        for triggered in triggered_rules:
            action = triggered['action']
            reason = triggered['reason']
            rule_name = triggered['name']
            
            signals['rules_triggered'].append(rule_name)
            signals['reasons'].append(f"{rule_name}: {reason}")
            
            # Priority 1: close_all overrides everything
            if action == 'close_all':
                signals['close_all'] = True
                signals['reason'] = reason
                signals['buy'] = False
                signals['sell'] = False
                signals['hold'] = False
                # Don't break - continue to collect all close_all reasons
                continue
            
            # Priority 2: hold blocks trading but doesn't override close_all
            if action == 'hold' and not signals['close_all']:
                signals['hold'] = True
                if not signals['reason']:
                    signals['reason'] = reason
                # Continue to check for other signals
            
            # Priority 3: buy/sell signals (can combine)
            if action == 'buy' and not signals['close_all'] and not signals['hold']:
                signals['buy'] = True
                if not signals['reason']:
                    signals['reason'] = reason
            
            if action == 'sell' and not signals['close_all'] and not signals['hold']:
                signals['sell'] = True
                if not signals['reason'] and not signals['buy']:
                    signals['reason'] = reason
        
        # Build combined reason string if multiple rules triggered
        if len(signals['rules_triggered']) > 1 and not signals['close_all']:
            signals['reason'] = '; '.join(signals['reasons'])
        elif not signals['reason'] and signals['rules_triggered']:
            signals['reason'] = signals['reasons'][0] if signals['reasons'] else ''
        
        return signals

