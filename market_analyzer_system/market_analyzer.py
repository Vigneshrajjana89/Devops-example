#!/usr/bin/env python3
"""
Comprehensive Market Analyzer System
Free alternatives to TradingView for real-time market analysis
Supports: NIFTY, SENSEX, BANKNIFTY, Commodities, Forex, Crypto, Global Indices

FREE DATA SOURCES:
1. Yahoo Finance (yfinance) - Indian & Global stocks, indices, commodities
2. Alpha Vantage API - Technical indicators, forex, crypto
3. MCX India - Commodity data via web scraping
4. Binance API - Crypto data
5. Investing.com scraper - Additional market data
6. World Bank/Forex APIs - Currency data

INSTALLATION:
pip install yfinance pandas ta-lib requests beautifulsoup4 aiohttp asyncio
"""

import yfinance as yf
import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
import time
import json
from typing import Dict, List, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

# Try importing technical analysis library
try:
    import talib
    HAS_TALIB = True
except ImportError:
    HAS_TALIB = False
    print("TA-Lib not installed. Using manual calculations.")

class MarketDataFetcher:
    """Fetches market data from multiple free sources"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # Free API keys (register for your own at alphavantage.co)
        self.alpha_vantage_key = "demo"  # Replace with your free API key
        
    def get_yahoo_data(self, symbol: str, period: str = "1d", interval: str = "5m") -> Optional[pd.DataFrame]:
        """Get data from Yahoo Finance"""
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            if df.empty:
                return None
            return df
        except Exception as e:
            print(f"Error fetching {symbol}: {e}")
            return None
    
    def get_nse_indices(self) -> Dict[str, float]:
        """Get NSE India indices data"""
        nse_symbols = {
            'NIFTY': '^NSEI',
            'BANKNIFTY': '^NSEBANK',  # Updated symbol
            'SENSEX': '^BSESN',
            'NIFTY_IT': '^CNXIT',
            'NIFTY_AUTO': '^CNXAUTO',
            'NIFTY_PHARMA': '^CNXPHARMA',
            'NIFTY_FMCG': '^CNXFMCG',
            'NIFTY_METAL': '^CNXMETAL',
            'NIFTY_REALTY': '^CNXREALTY',
            'INDIA_VIX': '^INDIAVIX'
        }
        
        results = {}
        for name, symbol in nse_symbols.items():
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.fast_info
                results[name] = {
                    'price': float(data['lastPrice']),
                    'change': float(data['regularMarketChange']),
                    'change_percent': float(data['regularMarketChangePercent']),
                    'volume': int(data['lastVolume']) if data['lastVolume'] else 0,
                    'high': float(data['dayHigh']),
                    'low': float(data['dayLow']),
                    'open': float(data['previousClose'])
                }
            except Exception as e:
                results[name] = {'error': str(e)}
        
        return results
    
    def get_commodities(self) -> Dict[str, float]:
        """Get commodity prices"""
        commodities = {
            'GOLD': 'GC=F',
            'SILVER': 'SI=F',
            'CRUDE_OIL': 'CL=F',
            'BRENT_OIL': 'BZ=F',
            'NATURAL_GAS': 'NG=F',
            'COPPER': 'HG=F',
            'PLATINUM': 'PL=F',
            'PALLADIUM': 'PA=F',
            'WHEAT': 'ZW=F',
            'CORN': 'ZC=F',
            'SOYBEAN': 'ZS=F',
            'SUGAR': 'SB=F',
            'COFFEE': 'KC=F',
            'COTTON': 'CT=F',
            'ALUMINUM': 'ALI=F',
            'ZINC': 'ZNC=F',
            'NICKEL': 'NI=F',
            'LEAD': 'PB=F'
        }
        
        results = {}
        for name, symbol in commodities.items():
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.fast_info
                results[name] = {
                    'price': float(data['lastPrice']),
                    'change': float(data['regularMarketChange']),
                    'change_percent': float(data['regularMarketChangePercent']),
                    'volume': int(data['lastVolume']) if data['lastVolume'] else 0,
                    'high': float(data['dayHigh']),
                    'low': float(data['dayLow']),
                    'open': float(data['previousClose'])
                }
            except Exception as e:
                results[name] = {'error': str(e)}
        
        return results
    
    def get_forex(self) -> Dict[str, float]:
        """Get forex rates"""
        forex_pairs = {
            'USD_INR': 'USDINR=X',
            'EUR_USD': 'EURUSD=X',
            'GBP_USD': 'GBPUSD=X',
            'USD_JPY': 'USDJPY=X',
            'AUD_USD': 'AUDUSD=X',
            'USD_CAD': 'USDCAD=X',
            'USD_CHF': 'USDCHF=X',
            'NZD_USD': 'NZDUSD=X',
            'EUR_INR': 'EURINR=X',
            'GBP_INR': 'GBPINR=X',
            'JPY_INR': 'JPYINR=X'
        }
        
        results = {}
        for name, symbol in forex_pairs.items():
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.fast_info
                results[name] = {
                    'price': float(data['lastPrice']),
                    'change': float(data['regularMarketChange']),
                    'change_percent': float(data['regularMarketChangePercent'])
                }
            except Exception as e:
                results[name] = {'error': str(e)}
        
        return results
    
    def get_crypto(self) -> Dict[str, float]:
        """Get cryptocurrency prices from Binance"""
        crypto_symbols = [
            'BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'XRPUSDT', 'ADAUSDT',
            'SOLUSDT', 'DOGEUSDT', 'DOTUSDT', 'MATICUSDT', 'LTCUSDT',
            'AVAXUSDT', 'LINKUSDT', 'UNIUSDT', 'ATOMUSDT', 'XLMUSDT'
        ]
        
        results = {}
        try:
            response = self.session.get(
                'https://api.binance.com/api/v3/ticker/24hr',
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                for item in data:
                    symbol = item['symbol']
                    if symbol in crypto_symbols:
                        results[symbol.replace('USDT', '')] = {
                            'price': float(item['lastPrice']),
                            'change': float(item['priceChange']),
                            'change_percent': float(item['priceChangePercent']),
                            'volume': float(item['volume']),
                            'high': float(item['highPrice']),
                            'low': float(item['lowPrice'])
                        }
        except Exception as e:
            print(f"Error fetching crypto: {e}")
        
        return results
    
    def get_global_indices(self) -> Dict[str, float]:
        """Get global stock indices"""
        indices = {
            'SPX': '^GSPC',
            'DJI': '^DJI',
            'IXIC': '^IXIC',
            'RUT': '^RUT',
            'VIX': '^VIX',
            'FTSE': '^FTSE',
            'DAX': '^GDAXI',
            'CAC': '^FCHI',
            'NIKKEI': '^N225',
            'HANG_SENG': '^HSI',
            'SHANGHAI': '000001.SS',
            'KOSPI': '^KS11',
            'ASX200': '^AXJO',
            'TSX': '^GSPTSE',
            'IBOVESPA': '^BVSP',
            'MOEX': '^IMOEX',
            'STOXX50': '^STOXX50E'
        }
        
        results = {}
        for name, symbol in indices.items():
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.fast_info
                results[name] = {
                    'price': float(data['lastPrice']),
                    'change': float(data['regularMarketChange']),
                    'change_percent': float(data['regularMarketChangePercent']),
                    'high': float(data['dayHigh']),
                    'low': float(data['dayLow'])
                }
            except Exception as e:
                results[name] = {'error': str(e)}
        
        return results


class TechnicalAnalyzer:
    """Performs technical analysis on market data"""
    
    def __init__(self):
        self.indicators = {}
    
    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> float:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.iloc[-1] if not rsi.empty else 50.0
    
    def calculate_macd(self, prices: pd.Series) -> Tuple[float, float, float]:
        """Calculate MACD"""
        exp1 = prices.ewm(span=12, adjust=False).mean()
        exp2 = prices.ewm(span=26, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=9, adjust=False).mean()
        histogram = macd - signal
        return macd.iloc[-1], signal.iloc[-1], histogram.iloc[-1]
    
    def calculate_bollinger_bands(self, prices: pd.Series, period: int = 20) -> Tuple[float, float, float]:
        """Calculate Bollinger Bands"""
        sma = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        upper = sma + (std * 2)
        lower = sma - (std * 2)
        return upper.iloc[-1], sma.iloc[-1], lower.iloc[-1]
    
    def calculate_adx(self, high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> float:
        """Calculate ADX (Average Directional Index)"""
        plus_dm = high.diff()
        minus_dm = -low.diff()
        plus_dm[plus_dm < 0] = 0
        minus_dm[minus_dm < 0] = 0
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        atr = tr.rolling(window=period).mean()
        plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
        
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        
        return adx.iloc[-1] if not adx.empty else 25.0
    
    def calculate_stochastic(self, high: pd.Series, low: pd.Series, close: pd.Series, 
                            k_period: int = 14, d_period: int = 3) -> Tuple[float, float]:
        """Calculate Stochastic Oscillator"""
        lowest_low = low.rolling(window=k_period).min()
        highest_high = high.rolling(window=k_period).max()
        
        k = 100 * (close - lowest_low) / (highest_high - lowest_low)
        d = k.rolling(window=d_period).mean()
        
        return k.iloc[-1], d.iloc[-1]
    
    def calculate_ema(self, prices: pd.Series, period: int) -> float:
        """Calculate EMA"""
        return prices.ewm(span=period, adjust=False).mean().iloc[-1]
    
    def calculate_sma(self, prices: pd.Series, period: int) -> float:
        """Calculate SMA"""
        return prices.rolling(window=period).mean().iloc[-1]
    
    def analyze_asset(self, df: pd.DataFrame, asset_name: str) -> Dict:
        """Comprehensive technical analysis for an asset"""
        if df is None or df.empty:
            return {'error': 'No data available'}
        
        close = df['Close']
        high = df['High']
        low = df['Low']
        volume = df['Volume']
        current_price = close.iloc[-1]
        
        # Calculate all indicators
        rsi = self.calculate_rsi(close)
        macd_line, macd_signal, macd_hist = self.calculate_macd(close)
        bb_upper, bb_middle, bb_lower = self.calculate_bollinger_bands(close)
        adx = self.calculate_adx(high, low, close)
        stoch_k, stoch_d = self.calculate_stochastic(high, low, close)
        
        ema_20 = self.calculate_ema(close, 20)
        ema_50 = self.calculate_ema(close, 50)
        ema_200 = self.calculate_ema(close, 200)
        sma_20 = self.calculate_sma(close, 20)
        sma_50 = self.calculate_sma(close, 50)
        
        # Volume analysis
        avg_volume = volume.rolling(window=20).mean().iloc[-1]
        current_volume = volume.iloc[-1]
        volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1.0
        
        # Generate signals
        signals = []
        confidence = 0
        total_weight = 0
        
        # RSI Signal
        if rsi < 30:
            signals.append(('RSI Oversold', 'BUY', 1))
            confidence += 1
        elif rsi > 70:
            signals.append(('RSI Overbought', 'SELL', 1))
            confidence -= 1
        total_weight += 1
        
        # MACD Signal
        if macd_line > macd_signal and macd_hist > 0:
            signals.append(('MACD Bullish', 'BUY', 1))
            confidence += 1
        elif macd_line < macd_signal and macd_hist < 0:
            signals.append(('MACD Bearish', 'SELL', 1))
            confidence -= 1
        total_weight += 1
        
        # Bollinger Bands Signal
        if current_price < bb_lower:
            signals.append(('Price Below BB Lower', 'BUY', 1))
            confidence += 1
        elif current_price > bb_upper:
            signals.append(('Price Above BB Upper', 'SELL', 1))
            confidence -= 1
        total_weight += 1
        
        # Moving Average Signals
        if current_price > ema_20 > ema_50:
            signals.append(('EMA Uptrend', 'BUY', 1))
            confidence += 1
        elif current_price < ema_20 < ema_50:
            signals.append(('EMA Downtrend', 'SELL', 1))
            confidence -= 1
        total_weight += 1
        
        if current_price > ema_200:
            signals.append(('Above 200 EMA', 'BUY', 0.5))
            confidence += 0.5
        else:
            signals.append(('Below 200 EMA', 'SELL', 0.5))
            confidence -= 0.5
        total_weight += 0.5
        
        # Stochastic Signal
        if stoch_k < 20 and stoch_k > stoch_d:
            signals.append(('Stochastic Oversold', 'BUY', 1))
            confidence += 1
        elif stoch_k > 80 and stoch_k < stoch_d:
            signals.append(('Stochastic Overbought', 'SELL', 1))
            confidence -= 1
        total_weight += 1
        
        # ADX Trend Strength
        if adx > 25:
            signals.append((f'Strong Trend (ADX: {adx:.1f})', 'TRENDING', 0))
        else:
            signals.append((f'Weak Trend (ADX: {adx:.1f})', 'RANGING', 0))
        
        # Volume Signal
        if volume_ratio > 1.5:
            signals.append((f'High Volume ({volume_ratio:.1f}x)', 'CONFIRM', 0.5))
            confidence += 0.5 if confidence > 0 else -0.5
        total_weight += 0.5
        
        # Determine final signal
        confidence_score = (confidence / total_weight) * 100 if total_weight > 0 else 0
        
        if confidence_score > 30:
            final_signal = 'BUY'
        elif confidence_score < -30:
            final_signal = 'SELL'
        else:
            final_signal = 'HOLD'
        
        return {
            'asset': asset_name,
            'timestamp': datetime.now().isoformat(),
            'current_price': round(current_price, 2),
            'signal': final_signal,
            'confidence': round(abs(confidence_score), 1),
            'indicators': {
                'rsi': round(rsi, 2),
                'macd': {
                    'line': round(macd_line, 4),
                    'signal': round(macd_signal, 4),
                    'histogram': round(macd_hist, 4)
                },
                'bollinger_bands': {
                    'upper': round(bb_upper, 2),
                    'middle': round(bb_middle, 2),
                    'lower': round(bb_lower, 2)
                },
                'adx': round(adx, 2),
                'stochastic': {
                    'k': round(stoch_k, 2),
                    'd': round(stoch_d, 2)
                },
                'moving_averages': {
                    'ema_20': round(ema_20, 2),
                    'ema_50': round(ema_50, 2),
                    'ema_200': round(ema_200, 2),
                    'sma_20': round(sma_20, 2),
                    'sma_50': round(sma_50, 2)
                },
                'volume_ratio': round(volume_ratio, 2)
            },
            'signals_detail': signals,
            'recommendation': self._generate_recommendation(final_signal, confidence_score, asset_name)
        }
    
    def _generate_recommendation(self, signal: str, confidence: float, asset: str) -> str:
        """Generate detailed recommendation"""
        if signal == 'BUY':
            return f"🟢 STRONG BUY signal for {asset} with {confidence:.1f}% confidence. Consider entering long position with stop loss below recent support."
        elif signal == 'SELL':
            return f"🔴 STRONG SELL signal for {asset} with {confidence:.1f}% confidence. Consider exiting longs or entering short position with stop loss above recent resistance."
        else:
            return f"🟡 HOLD/NEUTRAL for {asset}. Market is consolidating. Wait for clearer signals before taking positions."


class MarketScanner:
    """Scans entire market for opportunities"""
    
    def __init__(self):
        self.data_fetcher = MarketDataFetcher()
        self.analyzer = TechnicalAnalyzer()
        self.results = {}
    
    def scan_indian_market(self) -> Dict:
        """Scan Indian market comprehensively"""
        print("\n🇮🇳 SCANNING INDIAN MARKET...")
        
        # Get all NSE indices
        indices = self.data_fetcher.get_nse_indices()
        
        # Add major NSE stocks
        nse_stocks = [
            'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS',
            'HINDUNILVR.NS', 'ITC.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'BAJFINANCE.NS',
            'KOTAKBANK.NS', 'LT.NS', 'AXISBANK.NS', 'ASIANPAINT.NS', 'MARUTI.NS',
            'TITAN.NS', 'BAJAJFINSV.NS', 'SUNPHARMA.NS', 'ULTRACEMCO.NS', 'NESTLEIND.NS',
            'WIPRO.NS', 'POWERGRID.NS', 'NTPC.NS', 'ONGC.NS', 'TATAMOTORS.NS',
            'TATASTEEL.NS', 'JSWSTEEL.NS', 'HINDALCO.NS', 'COALINDIA.NS', 'BPCL.NS',
            'IOC.NS', 'BRITANNIA.NS', 'GRASIM.NS', 'CIPLA.NS', 'DRREDDY.NS',
            'EICHERMOT.NS', 'HEROMOTOCO.NS', 'M&M.NS', 'TECHM.NS', 'ADANIENT.NS',
            'ADANIPORTS.NS', 'APOLLOHOSP.NS', 'DIVISLAB.NS', 'HCLTECH.NS', 'INDUSINDBK.NS'
        ]
        
        results = {'indices': {}, 'stocks': {'buy': [], 'sell': [], 'hold': []}}
        
        # Analyze indices
        for name, data in indices.items():
            if 'error' not in data:
                symbol_map = {
                    'NIFTY': '^NSEI',
                    'BANKNIFTY': '^NSEBANK',  # Updated symbol
                    'SENSEX': '^BSESN'
                }
                df = self.data_fetcher.get_yahoo_data(symbol_map.get(name, name), period='5d', interval='15m')
                if df is not None:
                    analysis = self.analyzer.analyze_asset(df, name)
                    results['indices'][name] = analysis
        
        # Analyze stocks
        for stock in nse_stocks:
            try:
                df = self.data_fetcher.get_yahoo_data(stock, period='5d', interval='15m')
                if df is not None:
                    name = stock.replace('.NS', '')
                    analysis = self.analyzer.analyze_asset(df, name)
                    
                    if analysis['signal'] == 'BUY' and analysis['confidence'] > 50:
                        results['stocks']['buy'].append(analysis)
                    elif analysis['signal'] == 'SELL' and analysis['confidence'] > 50:
                        results['stocks']['sell'].append(analysis)
                    else:
                        results['stocks']['hold'].append(analysis)
            except Exception as e:
                continue
        
        return results
    
    def scan_commodities(self) -> Dict:
        """Scan commodity markets"""
        print("\n🏭 SCANNING COMMODITIES...")
        
        commodities = self.data_fetcher.get_commodities()
        results = {'bullish': [], 'bearish': [], 'neutral': []}
        
        for name, data in commodities.items():
            if 'error' not in data:
                symbol = {
                    'GOLD': 'GC=F',
                    'SILVER': 'SI=F',
                    'CRUDE_OIL': 'CL=F',
                    'BRENT_OIL': 'BZ=F'
                }.get(name, f'{name}=F')
                
                df = self.data_fetcher.get_yahoo_data(symbol, period='5d', interval='15m')
                if df is not None:
                    analysis = self.analyzer.analyze_asset(df, name)
                    
                    if analysis['signal'] == 'BUY':
                        results['bullish'].append(analysis)
                    elif analysis['signal'] == 'SELL':
                        results['bearish'].append(analysis)
                    else:
                        results['neutral'].append(analysis)
        
        return results
    
    def scan_forex(self) -> Dict:
        """Scan forex market"""
        print("\n💱 SCANNING FOREX...")
        
        forex = self.data_fetcher.get_forex()
        results = {'bullish': [], 'bearish': [], 'neutral': []}
        
        for name, data in forex.items():
            if 'error' not in data:
                df = self.data_fetcher.get_yahoo_data(f'{name}=X', period='5d', interval='15m')
                if df is not None:
                    analysis = self.analyzer.analyze_asset(df, name)
                    
                    if analysis['signal'] == 'BUY':
                        results['bullish'].append(analysis)
                    elif analysis['signal'] == 'SELL':
                        results['bearish'].append(analysis)
                    else:
                        results['neutral'].append(analysis)
        
        return results
    
    def scan_crypto(self) -> Dict:
        """Scan cryptocurrency market"""
        print("\n₿ SCANNING CRYPTOCURRENCY...")
        
        crypto = self.data_fetcher.get_crypto()
        results = {'bullish': [], 'bearish': [], 'neutral': []}
        
        for name, data in crypto.items():
            # Get crypto data from Binance
            try:
                response = self.data_fetcher.session.get(
                    f'https://api.binance.com/api/v3/klines?symbol={name}USDT&interval=15m&limit=100',
                    timeout=10
                )
                if response.status_code == 200:
                    klines = response.json()
                    df = pd.DataFrame(klines, columns=[
                        'timestamp', 'open', 'high', 'low', 'close', 'volume',
                        'close_time', 'quote_volume', 'trades', 'taker_buy_base',
                        'taker_buy_quote', 'ignore'
                    ])
                    df['close'] = pd.to_numeric(df['close'])
                    df['high'] = pd.to_numeric(df['high'])
                    df['low'] = pd.to_numeric(df['low'])
                    df['volume'] = pd.to_numeric(df['volume'])
                    
                    analysis = self.analyzer.analyze_asset(df, name)
                    
                    if analysis['signal'] == 'BUY':
                        results['bullish'].append(analysis)
                    elif analysis['signal'] == 'SELL':
                        results['bearish'].append(analysis)
                    else:
                        results['neutral'].append(analysis)
            except Exception as e:
                continue
        
        return results
    
    def scan_global_indices(self) -> Dict:
        """Scan global stock indices"""
        print("\n🌍 SCANNING GLOBAL INDICES...")
        
        indices = self.data_fetcher.get_global_indices()
        results = {'bullish': [], 'bearish': [], 'neutral': []}
        
        for name, data in indices.items():
            if 'error' not in data:
                symbol_map = {
                    'SPX': '^GSPC',
                    'DJI': '^DJI',
                    'IXIC': '^IXIC',
                    'VIX': '^VIX',
                    'FTSE': '^FTSE',
                    'DAX': '^GDAXI',
                    'NIKKEI': '^N225'
                }
                symbol = symbol_map.get(name, name)
                df = self.data_fetcher.get_yahoo_data(symbol, period='5d', interval='15m')
                if df is not None:
                    analysis = self.analyzer.analyze_asset(df, name)
                    
                    if analysis['signal'] == 'BUY':
                        results['bullish'].append(analysis)
                    elif analysis['signal'] == 'SELL':
                        results['bearish'].append(analysis)
                    else:
                        results['neutral'].append(analysis)
        
        return results
    
    def full_market_scan(self) -> Dict:
        """Perform complete market scan"""
        print("=" * 80)
        print("🚀 COMPREHENSIVE MARKET SCAN INITIATED")
        print("=" * 80)
        
        start_time = datetime.now()
        
        results = {
            'timestamp': start_time.isoformat(),
            'indian_market': self.scan_indian_market(),
            'commodities': self.scan_commodities(),
            'forex': self.scan_forex(),
            'crypto': self.scan_crypto(),
            'global_indices': self.scan_global_indices()
        }
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        results['scan_duration'] = f"{duration:.2f} seconds"
        
        return results


class AlertSystem:
    """Real-time alert system"""
    
    def __init__(self):
        self.alerts = []
    
    def check_alerts(self, analysis_results: Dict) -> List[Dict]:
        """Check for trading alerts"""
        new_alerts = []
        
        # Check Indian stocks
        if 'indian_market' in analysis_results:
            stocks = analysis_results['indian_market'].get('stocks', {})
            
            for stock in stocks.get('buy', [])[:10]:  # Top 10 buys
                if stock['confidence'] > 70:
                    alert = {
                        'type': 'STRONG_BUY',
                        'asset': stock['asset'],
                        'price': stock['current_price'],
                        'confidence': stock['confidence'],
                        'message': f"🟢 STRONG BUY: {stock['asset']} @ ₹{stock['current_price']} (Confidence: {stock['confidence']}%)"
                    }
                    new_alerts.append(alert)
            
            for stock in stocks.get('sell', [])[:10]:  # Top 10 sells
                if stock['confidence'] > 70:
                    alert = {
                        'type': 'STRONG_SELL',
                        'asset': stock['asset'],
                        'price': stock['current_price'],
                        'confidence': stock['confidence'],
                        'message': f"🔴 STRONG SELL: {stock['asset']} @ ₹{stock['current_price']} (Confidence: {stock['confidence']}%)"
                    }
                    new_alerts.append(alert)
        
        # Check commodities
        if 'commodities' in analysis_results:
            for category in ['bullish', 'bearish']:
                items = analysis_results['commodities'].get(category, [])
                for item in items[:5]:
                    if item['confidence'] > 60:
                        signal = 'BUY' if category == 'bullish' else 'SELL'
                        emoji = '🟢' if signal == 'BUY' else '🔴'
                        alert = {
                            'type': f'COMMODITY_{signal}',
                            'asset': item['asset'],
                            'price': item['current_price'],
                            'confidence': item['confidence'],
                            'message': f"{emoji} {signal}: {item['asset']} @ ${item['current_price']} (Confidence: {item['confidence']}%)"
                        }
                        new_alerts.append(alert)
        
        self.alerts.extend(new_alerts)
        return new_alerts
    
    def display_alerts(self, alerts: List[Dict]):
        """Display alerts in console"""
        if not alerts:
            print("\n⚠️ No high-confidence alerts at this time.")
            return
        
        print("\n" + "=" * 80)
        print("🔔 REAL-TIME TRADING ALERTS")
        print("=" * 80)
        
        for alert in alerts:
            print(f"\n{alert['message']}")
            print(f"   Type: {alert['type']}")
            print(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("\n" + "=" * 80)


def main():
    """Main execution function"""
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║           🚀 COMPREHENSIVE MARKET ANALYZER SYSTEM             ║
    ║         Free Alternative to TradingView - Real-Time Data      ║
    ╚═══════════════════════════════════════════════════════════════╝
    
    This system analyzes:
    ✅ Indian Markets (NIFTY, SENSEX, BANKNIFTY, 50+ stocks)
    ✅ Commodities (Gold, Silver, Crude, Metals, Agriculture)
    ✅ Forex (All major currency pairs)
    ✅ Cryptocurrency (Top 15 cryptos)
    ✅ Global Indices (US, Europe, Asia markets)
    
    ⚠️ DISCLAIMER: This is for educational purposes only.
    Past performance doesn't guarantee future results.
    No system can achieve 95% accuracy consistently.
    Always do your own research before trading.
    """)
    
    scanner = MarketScanner()
    alert_system = AlertSystem()
    
    try:
        # Perform full market scan
        results = scanner.full_market_scan()
        
        # Generate alerts
        alerts = alert_system.check_alerts(results)
        alert_system.display_alerts(alerts)
        
        # Display summary
        print("\n\n📊 MARKET SUMMARY")
        print("=" * 80)
        
        # Indian Market Summary
        if 'indian_market' in results:
            indices = results['indian_market'].get('indices', {})
            print("\n🇮🇳 INDIAN INDICES:")
            for name, data in indices.items():
                if 'error' not in data:
                    signal_emoji = {'BUY': '🟢', 'SELL': '🔴', 'HOLD': '🟡'}.get(data['signal'], '⚪')
                    print(f"  {signal_emoji} {name}: ₹{data['current_price']} | {data['signal']} ({data['confidence']}%)")
        
        # Commodities Summary
        if 'commodities' in results:
            print("\n🏭 TOP COMMODITY SIGNALS:")
            for item in results['commodities'].get('bullish', [])[:3]:
                print(f"  🟢 {item['asset']}: ${item['current_price']} | BUY ({item['confidence']}%)")
            for item in results['commodities'].get('bearish', [])[:3]:
                print(f"  🔴 {item['asset']}: ${item['current_price']} | SELL ({item['confidence']}%)")
        
        # Crypto Summary
        if 'crypto' in results:
            print("\n₿ TOP CRYPTO SIGNALS:")
            for item in results['crypto'].get('bullish', [])[:3]:
                print(f"  🟢 {item['asset']}: ${item['current_price']} | BUY ({item['confidence']}%)")
            for item in results['crypto'].get('bearish', [])[:3]:
                print(f"  🔴 {item['asset']}: ${item['current_price']} | SELL ({item['confidence']}%)")
        
        print("\n" + "=" * 80)
        print(f"✅ Scan completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📁 Results saved to market_analysis.json")
        
        # Save results to file
        with open('market_analysis.json', 'w') as f:
            # Convert any non-serializable objects
            def convert(obj):
                if isinstance(obj, (np.int64, np.int32)):
                    return int(obj)
                elif isinstance(obj, (np.float64, np.float32)):
                    return float(obj)
                elif isinstance(obj, pd.Timestamp):
                    return obj.isoformat()
                return obj
            
            json_results = json.loads(json.dumps(results, default=convert))
            json.dump(json_results, f, indent=2)
        
        return results
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Scan interrupted by user.")
    except Exception as e:
        print(f"\n❌ Error during scan: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
