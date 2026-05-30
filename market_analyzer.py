#!/usr/bin/env python3
"""
Real-Time Market Analyzer for Indian Markets
Analyzes NIFTY, SENSEX, BANKNIFTY and Commodities
Provides Buy/Sell signals based on technical indicators

Note: Uses free Yahoo Finance API with 15-min delayed data for Indian markets.
For real-time data, you need a paid subscription or broker API.
"""

import yfinance as yf
import pandas as pd
import numpy as np
import ta
from datetime import datetime
import time
import json
import os
from typing import Dict, List, Optional

# Configuration
INDICES = {
    'NIFTY': '^NSI',
    'SENSEX': '^BSESN',
    'BANKNIFTY': '^NSEBANK',
    'GOLD': 'GC=F',
    'SILVER': 'SI=F',
    'CRUDE_OIL': 'CL=F',
    'COPPER': 'HG=F'
}

class MarketAnalyzer:
    def __init__(self):
        self.cache_dir = '/workspace/market_data'
        os.makedirs(self.cache_dir, exist_ok=True)
        self.signals_history = []
        
    def fetch_data(self, symbol: str, period: str = '1d', interval: str = '5m') -> Optional[pd.DataFrame]:
        """Fetch market data from Yahoo Finance"""
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            if df.empty:
                print(f"⚠️ No data available for {symbol}")
                return None
            return df
        except Exception as e:
            print(f"❌ Error fetching {symbol}: {e}")
            return None
    
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators"""
        if df is None or df.empty:
            return df
            
        df = df.copy()
        
        # Moving Averages
        df['SMA_20'] = ta.trend.sma_indicator(df['Close'], window=20)
        df['SMA_50'] = ta.trend.sma_indicator(df['Close'], window=50)
        df['EMA_12'] = ta.trend.ema_indicator(df['Close'], window=12)
        df['EMA_26'] = ta.trend.ema_indicator(df['Close'], window=26)
        
        # MACD
        macd = ta.trend.MACD(df['Close'])
        df['MACD'] = macd.macd()
        df['MACD_SIGNAL'] = macd.macd_signal()
        df['MACD_HIST'] = macd.macd_diff()
        
        # RSI
        df['RSI'] = ta.momentum.rsi(df['Close'], window=14)
        
        # Bollinger Bands
        bb = ta.volatility.BollingerBands(df['Close'])
        df['BB_UPPER'] = bb.bollinger_hband()
        df['BB_MIDDLE'] = bb.bollinger_mavg()
        df['BB_LOWER'] = bb.bollinger_lband()
        
        # Stochastic Oscillator
        sto = ta.momentum.StochasticOscillator(df['High'], df['Low'], df['Close'])
        df['STOCH_K'] = sto.stoch()
        df['STOCH_D'] = sto.stoch_signal()
        
        # ADX (Trend Strength)
        df['ADX'] = ta.trend.adx(df['High'], df['Low'], df['Close'], window=14)
        
        # Volume indicators
        df['VWAP'] = (df['Close'] * df['Volume']).cumsum() / df['Volume'].cumsum()
        df['OBV'] = ta.volume.on_balance_volume(df['Close'], df['Volume'])
        
        return df
    
    def generate_signal(self, df: pd.DataFrame, symbol: str) -> Dict:
        """Generate Buy/Sell signal based on multiple indicators"""
        if df is None or len(df) < 50:
            return {'signal': 'HOLD', 'confidence': 0, 'reasons': ['Insufficient data']}
        
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        reasons = []
        buy_score = 0
        sell_score = 0
        
        # Trend Analysis (Moving Averages)
        if latest['Close'] > latest['SMA_20'] > latest['SMA_50']:
            buy_score += 2
            reasons.append("✓ Uptrend (Price > SMA20 > SMA50)")
        elif latest['Close'] < latest['SMA_20'] < latest['SMA_50']:
            sell_score += 2
            reasons.append("✗ Downtrend (Price < SMA20 < SMA50)")
        
        # MACD Crossover
        if latest['MACD'] > latest['MACD_SIGNAL'] and prev['MACD'] <= prev['MACD_SIGNAL']:
            buy_score += 2
            reasons.append("✓ MACD Bullish Crossover")
        elif latest['MACD'] < latest['MACD_SIGNAL'] and prev['MACD'] >= prev['MACD_SIGNAL']:
            sell_score += 2
            reasons.append("✗ MACD Bearish Crossover")
        
        # RSI Analysis
        if latest['RSI'] < 30:
            buy_score += 1
            reasons.append("✓ RSI Oversold (<30)")
        elif latest['RSI'] > 70:
            sell_score += 1
            reasons.append("✗ RSI Overbought (>70)")
        
        # Bollinger Bands
        if latest['Close'] < latest['BB_LOWER']:
            buy_score += 1
            reasons.append("✓ Price below Lower BB (Potential bounce)")
        elif latest['Close'] > latest['BB_UPPER']:
            sell_score += 1
            reasons.append("✗ Price above Upper BB (Potential pullback)")
        
        # Stochastic
        if latest['STOCH_K'] < 20 and latest['STOCH_K'] > prev['STOCH_K']:
            buy_score += 1
            reasons.append("✓ Stochastic oversold with upward momentum")
        elif latest['STOCH_K'] > 80 and latest['STOCH_K'] < prev['STOCH_K']:
            sell_score += 1
            reasons.append("✗ Stochastic overbought with downward momentum")
        
        # ADX Trend Strength
        if latest['ADX'] > 25:
            if latest['Close'] > latest['SMA_20']:
                buy_score += 1
                reasons.append("✓ Strong uptrend (ADX > 25)")
            else:
                sell_score += 1
                reasons.append("✗ Strong downtrend (ADX > 25)")
        
        # Volume Confirmation
        avg_volume = df['Volume'].iloc[-20:].mean()
        if latest['Volume'] > avg_volume * 1.5:
            if latest['Close'] > prev['Close']:
                buy_score += 1
                reasons.append("✓ High volume with price increase")
            else:
                sell_score += 1
                reasons.append("✗ High volume with price decrease")
        
        # Determine final signal
        total_score = buy_score + sell_score
        if total_score == 0:
            signal = 'HOLD'
            confidence = 0
        elif buy_score > sell_score:
            signal = 'BUY'
            confidence = min((buy_score / (buy_score + sell_score)) * 100, 95)
        else:
            signal = 'SELL'
            confidence = min((sell_score / (buy_score + sell_score)) * 100, 95)
        
        # Add current price info
        current_price = latest['Close']
        change_pct = ((current_price - df.iloc[-2]['Close']) / df.iloc[-2]['Close']) * 100
        
        return {
            'symbol': symbol,
            'signal': signal,
            'confidence': round(confidence, 2),
            'price': round(current_price, 2),
            'change_pct': round(change_pct, 2),
            'rsi': round(latest['RSI'], 2),
            'macd': round(latest['MACD'], 4),
            'adx': round(latest['ADX'], 2),
            'volume_ratio': round(latest['Volume'] / avg_volume, 2),
            'reasons': reasons,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'buy_score': buy_score,
            'sell_score': sell_score
        }
    
    def analyze_all_markets(self) -> List[Dict]:
        """Analyze all configured markets"""
        print("\n" + "="*80)
        print(f"📊 MARKET ANALYSIS REPORT - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        results = []
        
        for name, symbol in INDICES.items():
            print(f"\n🔍 Analyzing {name} ({symbol})...")
            
            # Fetch data
            df = self.fetch_data(symbol, period='5d', interval='5m')
            
            if df is not None:
                # Calculate indicators
                df = self.calculate_indicators(df)
                
                # Generate signal
                signal = self.generate_signal(df, name)
                results.append(signal)
                
                # Display summary
                self.print_signal_summary(signal)
            else:
                print(f"⚠️ Could not analyze {name}")
        
        return results
    
    def print_signal_summary(self, signal: Dict):
        """Print formatted signal summary"""
        emoji = {'BUY': '🟢', 'SELL': '🔴', 'HOLD': '🟡'}
        color_code = {'BUY': '\033[92m', 'SELL': '\033[91m', 'HOLD': '\033[93m'}
        reset = '\033[0m'
        
        print(f"\n{emoji.get(signal['signal'], '')} {color_code.get(signal['signal'], '')}"
              f"{signal['symbol']}: {signal['signal']} (Confidence: {signal['confidence']}%){reset}")
        print(f"   Price: ₹{signal['price']} ({signal['change_pct']:+.2f}%)")
        print(f"   RSI: {signal['rsi']} | MACD: {signal['macd']} | ADX: {signal['adx']}")
        print(f"   Volume Ratio: {signal['volume_ratio']}x")
        
        if signal['reasons']:
            print("   Key Factors:")
            for reason in signal['reasons'][:5]:  # Show top 5 reasons
                print(f"      {reason}")
    
    def save_signals(self, signals: List[Dict], filename: str = 'market_signals.json'):
        """Save signals to JSON file"""
        filepath = os.path.join(self.cache_dir, filename)
        with open(filepath, 'w') as f:
            json.dump(signals, f, indent=2)
        print(f"\n💾 Signals saved to {filepath}")
    
    def load_previous_signals(self, filename: str = 'market_signals.json') -> List[Dict]:
        """Load previous signals for comparison"""
        filepath = os.path.join(self.cache_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                return json.load(f)
        return []
    
    def detect_signal_changes(self, current: List[Dict], previous: List[Dict]) -> List[Dict]:
        """Detect new or changed signals"""
        changes = []
        prev_dict = {s['symbol']: s for s in previous}
        
        for curr in current:
            prev = prev_dict.get(curr['symbol'])
            if prev is None:
                changes.append({
                    'type': 'NEW',
                    'symbol': curr['symbol'],
                    'new_signal': curr['signal'],
                    'details': curr
                })
            elif prev['signal'] != curr['signal']:
                changes.append({
                    'type': 'CHANGED',
                    'symbol': curr['symbol'],
                    'old_signal': prev['signal'],
                    'new_signal': curr['signal'],
                    'details': curr
                })
        
        return changes
    
    def run_continuous_monitoring(self, interval_minutes: int = 5):
        """Run continuous monitoring with alerts"""
        print(f"\n🚀 Starting continuous market monitoring (every {interval_minutes} minutes)...")
        print("Press Ctrl+C to stop\n")
        
        try:
            while True:
                current_signals = self.analyze_all_markets()
                previous_signals = self.load_previous_signals()
                
                # Detect changes
                changes = self.detect_signal_changes(current_signals, previous_signals)
                
                if changes:
                    print("\n" + "!"*80)
                    print("🚨 SIGNAL ALERTS 🚨")
                    print("!"*80)
                    
                    for change in changes:
                        if change['type'] == 'NEW':
                            print(f"\n🆕 NEW SIGNAL: {change['symbol']} → {change['new_signal']}")
                        else:
                            print(f"\n🔄 SIGNAL CHANGE: {change['symbol']} {change['old_signal']} → {change['new_signal']}")
                        
                        details = change['details']
                        print(f"   Confidence: {details['confidence']}%")
                        print(f"   Price: ₹{details['price']}")
                        if details['reasons']:
                            print("   Reasons:")
                            for reason in details['reasons'][:3]:
                                print(f"      {reason}")
                    
                    print("\n" + "!"*80)
                
                # Save current signals
                self.save_signals(current_signals)
                
                # Wait for next iteration
                print(f"\n⏳ Next update in {interval_minutes} minutes...")
                time.sleep(interval_minutes * 60)
                
        except KeyboardInterrupt:
            print("\n\n⛔ Monitoring stopped by user")


def main():
    analyzer = MarketAnalyzer()
    
    print("""
╔═══════════════════════════════════════════════════════════════╗
║           📈 REAL-TIME MARKET ANALYZER 📉                     ║
║                                                               ║
║   Analyzing: NIFTY, SENSEX, BANKNIFTY, GOLD, SILVER,          ║
║              CRUDE OIL, COPPER                                ║
║                                                               ║
║   ⚠️  DISCLAIMER:                                              ║
║   - Data may be 15-min delayed for Indian markets             ║
║   - No system guarantees 95% accuracy                         ║
║   - This is for educational purposes only                     ║
║   - Always do your own research before trading                ║
║   - Past performance doesn't guarantee future results         ║
╚═══════════════════════════════════════════════════════════════╝
    """)
    
    # Run single analysis
    print("\n📊 Running initial market analysis...\n")
    signals = analyzer.analyze_all_markets()
    
    # Save results
    analyzer.save_signals(signals)
    
    # Ask user if they want continuous monitoring
    print("\n" + "="*80)
    choice = input("\n🔄 Start continuous monitoring? (y/n): ").strip().lower()
    
    if choice == 'y':
        try:
            interval = int(input("Update interval in minutes (default 5): ") or "5")
            analyzer.run_continuous_monitoring(interval)
        except ValueError:
            print("Invalid input, using default 5 minutes")
            analyzer.run_continuous_monitoring(5)
    else:
        print("\n✅ Analysis complete. Check 'market_data/market_signals.json' for results.")
        print("\n💡 To run again: python market_analyzer.py")


if __name__ == "__main__":
    main()
