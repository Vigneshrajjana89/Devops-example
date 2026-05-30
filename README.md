# 📈 Real-Time Market Analyzer System

## Overview
A comprehensive market analysis system for Indian markets (NIFTY, SENSEX, BANKNIFTY) and commodities (GOLD, SILVER, CRUDE OIL, COPPER) with automated buy/sell signals and notifications.

## ⚠️ Important Disclaimers
- **No 95% Accuracy Guarantee**: No trading system can achieve 95% accuracy. Professional traders typically achieve 55-65% win rates.
- **Delayed Data**: Free Yahoo Finance API provides 15-minute delayed data for Indian markets.
- **Educational Purpose**: This system is for educational purposes only. Always do your own research before trading.
- **Risk Warning**: Trading involves significant risk. Never trade with money you cannot afford to lose.

## Features

### Technical Indicators Used:
- Moving Averages (SMA 20, 50; EMA 12, 26)
- MACD (Moving Average Convergence Divergence)
- RSI (Relative Strength Index)
- Bollinger Bands
- Stochastic Oscillator
- ADX (Average Directional Index)
- Volume Analysis (VWAP, OBV)

### Signal Generation Logic:
The system uses a scoring algorithm based on multiple indicators:
- **Trend Analysis** (2 points): Price position relative to moving averages
- **MACD Crossover** (2 points): Bullish/Bearish crossovers
- **RSI Levels** (1 point): Overbought/Oversold conditions
- **Bollinger Bands** (1 point): Price position relative to bands
- **Stochastic** (1 point): Momentum confirmation
- **ADX Trend Strength** (1 point): Strong trend confirmation
- **Volume Confirmation** (1 point): High volume with price movement

### Notification Channels:
- Console alerts (built-in)
- Telegram bot notifications
- Email notifications

## Installation

### Prerequisites:
```bash
pip install yfinance pandas ta numpy schedule requests
```

### Files Created:
1. `market_analyzer.py` - Main analysis engine
2. `notification_system.py` - Alert notification system
3. `backtesting_tool.py` - Strategy backtesting (coming soon)
4. `market_data/` - Directory for storing signals and cache

## Usage

### Quick Start:
```bash
python market_analyzer.py
```

This will:
1. Analyze all configured markets
2. Display buy/sell signals with confidence levels
3. Show key technical indicators
4. Save results to `market_data/market_signals.json`
5. Offer continuous monitoring option

### Continuous Monitoring:
```bash
python market_analyzer.py
# When prompted, enter 'y' for continuous monitoring
# Set your preferred update interval (default: 5 minutes)
```

### Setup Notifications:

#### Telegram Setup:
1. Message @BotFather on Telegram
2. Send `/newbot` and follow instructions
3. Copy the bot token
4. Message @userinfobot to get your Chat ID
5. Run: `python notification_system.py`
6. Enter your credentials when prompted

#### Email Setup (Gmail Example):
1. Enable 2FA on your Gmail account
2. Generate an App Password: https://myaccount.google.com/apppasswords
3. Run: `python notification_system.py`
4. Enter SMTP details:
   - Server: smtp.gmail.com
   - Port: 587
   - Your email and app password

## Output Format

### Console Output Example:
```
🟢 NIFTY: BUY (Confidence: 75.0%)
   Price: ₹24567.80 (+1.25%)
   RSI: 45.32 | MACD: 125.45 | ADX: 28.5
   Volume Ratio: 1.8x
   Key Factors:
      ✓ Uptrend (Price > SMA20 > SMA50)
      ✓ MACD Bullish Crossover
      ✓ Strong uptrend (ADX > 25)
      ✓ High volume with price increase
```

### JSON Output:
Results are saved to `market_data/market_signals.json`:
```json
[
  {
    "symbol": "NIFTY",
    "signal": "BUY",
    "confidence": 75.0,
    "price": 24567.80,
    "change_pct": 1.25,
    "rsi": 45.32,
    "macd": 125.45,
    "adx": 28.5,
    "volume_ratio": 1.8,
    "reasons": ["Uptrend...", "MACD..."],
    "timestamp": "2024-01-15 10:30:00"
  }
]
```

## Signal Interpretation

### BUY Signal:
- Multiple indicators suggest upward momentum
- Consider entering long positions
- Set stop-loss below recent support

### SELL Signal:
- Multiple indicators suggest downward momentum
- Consider exiting long positions or entering short
- Set stop-loss above recent resistance

### HOLD Signal:
- Mixed or weak signals
- Wait for clearer confirmation
- Maintain current positions

## Improving Accuracy

### Tips for Better Results:
1. **Use Higher Timeframes**: Switch to 15m or 1h intervals for more reliable signals
2. **Combine with Fundamental Analysis**: Check news and earnings reports
3. **Risk Management**: Never risk more than 1-2% per trade
4. **Backtest First**: Test strategies on historical data before live trading
5. **Market Hours**: Trade during active market hours (9:15 AM - 3:30 PM IST)

### Customization:
Edit `market_analyzer.py` to adjust:
- Indicator parameters (lines 50-80)
- Scoring weights (lines 100-180)
- Confidence thresholds (line 190)
- Markets to analyze (INDICES dictionary at top)

## For Real-Time Data

### Paid Options:
1. **TradingView Pro+**: Connect via webhooks ($30/month)
2. **Broker APIs**: 
   - Zerodha Kite Connect (₹2000/month)
   - Upstox API (Free for customers)
   - Angel One SmartAPI (Free)
3. **TrueData**: Real-time Indian market data (₹3000/month)

### Integration Steps:
Replace `fetch_data()` method in `MarketAnalyzer` class with your chosen API.

## Troubleshooting

### Common Issues:

**"No data available"**:
- Yahoo Finance may have temporary issues
- Indian market symbols might be delisted/changed
- Try different time periods or intervals

**"Invalid value encountered"**:
- Insufficient historical data
- Increase the period parameter in `fetch_data()`

**Notifications not working**:
- Check API tokens/credentials
- Verify internet connection
- Check firewall settings

## Future Enhancements

Planned features:
- [ ] Backtesting module with historical performance
- [ ] Machine learning predictions
- [ ] Portfolio tracking
- [ ] Risk management calculator
- [ ] Web dashboard
- [ ] Mobile app integration
- [ ] Multi-broker order execution

## Support & Resources

### Learning Resources:
- Investopedia: Technical Analysis Basics
- TradingView: Community Ideas
- NSE India: Official Market Data
- SEBI: Investor Education

### Disclaimer:
This software is provided "as is" without warranty of any kind. The authors are not responsible for any financial losses. Always consult with a qualified financial advisor before making investment decisions.

---

**Created**: 2024
**License**: Educational Use Only
**Version**: 1.0
