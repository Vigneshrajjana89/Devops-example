# 🚀 Comprehensive Market Analyzer System

A **free alternative to TradingView** that provides real-time market analysis, technical indicators, and trading alerts for Indian markets, commodities, forex, crypto, and global indices.

## 📊 Features

### Markets Covered
- ✅ **Indian Markets**: NIFTY, SENSEX, BANKNIFTY, 50+ NSE stocks
- ✅ **Commodities**: Gold, Silver, Crude Oil, Natural Gas, Metals, Agriculture
- ✅ **Forex**: All major currency pairs (USD/INR, EUR/USD, etc.)
- ✅ **Cryptocurrency**: Bitcoin, Ethereum, and top 15 altcoins
- ✅ **Global Indices**: S&P 500, Dow Jones, NASDAQ, FTSE, DAX, Nikkei, etc.

### Technical Indicators (8+)
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)
- Bollinger Bands
- ADX (Average Directional Index)
- Stochastic Oscillator
- EMA (20, 50, 200 period)
- SMA (20, 50 period)
- Volume Analysis

### Alert System
- 🟢 BUY signals with confidence scores
- 🔴 SELL signals with confidence scores
- 🟡 HOLD/NEUTRAL signals
- Console notifications (built-in)
- Telegram bot integration (optional)
- Email alerts (optional)

## 🛠️ Installation

### Prerequisites
```bash
python3 --version  # Requires Python 3.7+
```

### Install Dependencies
```bash
cd market_analyzer_system
pip install yfinance pandas numpy requests beautifulsoup4 schedule aiohttp
```

### Optional: TA-Lib for Advanced Indicators
```bash
# Ubuntu/Debian
sudo apt-get install ta-lib

# macOS
brew install ta-lib

# Then install Python wrapper
pip install TA-Lib
```

## 🚀 Quick Start

### Run Single Market Scan
```bash
python market_analyzer.py
```

### Run Continuous Monitoring (Every 5 minutes)
```bash
python continuous_monitor.py
```

### Run Continuous Monitoring (Custom Interval)
```bash
python continuous_monitor.py --interval 10  # Scan every 10 minutes
```

### Run One-Time Scan Only
```bash
python continuous_monitor.py --once
```

### Setup Notifications
```bash
python notification_system.py
```

Then edit `notification_config.json` to enable Telegram or Email alerts.

## 📁 File Structure

```
market_analyzer_system/
├── market_analyzer.py       # Main analysis engine
├── notification_system.py   # Alert notifications (Telegram, Email, Console)
├── continuous_monitor.py    # 24/7 continuous monitoring
├── README.md                # This file
└── notification_config.json # Notification settings (created automatically)
```

## 📱 Setting Up Telegram Alerts

1. **Create a Telegram Bot**
   - Open Telegram and search for `@BotFather`
   - Send `/newbot` command
   - Follow instructions to create your bot
   - Copy the bot token

2. **Get Your Chat ID**
   - Search for `@userinfobot` on Telegram
   - Start the bot and it will show your chat ID

3. **Configure**
   ```json
   {
     "telegram": {
       "enabled": true,
       "bot_token": "YOUR_BOT_TOKEN",
       "chat_id": "YOUR_CHAT_ID"
     }
   }
   ```

## 📧 Setting Up Email Alerts (Gmail)

1. **Enable 2-Factor Authentication** on your Gmail account

2. **Generate App Password**
   - Go to Google Account Settings
   - Security → 2-Step Verification → App passwords
   - Generate a new app password

3. **Configure**
   ```json
   {
     "email": {
       "enabled": true,
       "smtp_server": "smtp.gmail.com",
       "smtp_port": 587,
       "sender_email": "your_email@gmail.com",
       "sender_password": "your_app_password",
       "recipient_email": "recipient@example.com"
     }
   }
   ```

## 📊 Output Example

```
================================================================================
🚀 COMPREHENSIVE MARKET SCAN INITIATED
================================================================================

🇮🇳 SCANNING INDIAN MARKET...
🏭 SCANNING COMMODITIES...
💱 SCANNING FOREX...
₿ SCANNING CRYPTOCURRENCY...
🌍 SCANNING GLOBAL INDICES...

================================================================================
🔔 REAL-TIME TRADING ALERTS
================================================================================

🟢 STRONG BUY: RELIANCE @ ₹2,450.50 (Confidence: 78%)
   Type: STRONG_BUY
   Time: 2024-01-15 14:30:00

🔴 STRONG SELL: GOLD @ $2,045.30 (Confidence: 82%)
   Type: COMMODITY_SELL
   Time: 2024-01-15 14:30:00

================================================================================

📊 MARKET SUMMARY
================================================================================

🇮🇳 INDIAN INDICES:
  🟢 NIFTY: ₹21,450.00 | BUY (65%)
  🔴 BANKNIFTY: ₹47,200.00 | SELL (72%)
  🟡 SENSEX: ₹71,500.00 | HOLD (45%)

🏭 TOP COMMODITY SIGNALS:
  🟢 CRUDE_OIL: $78.50 | BUY (68%)
  🔴 SILVER: $23.20 | SELL (75%)

₿ TOP CRYPTO SIGNALS:
  🟢 BTC: $42,500 | BUY (71%)
  🔴 ETH: $2,280 | SELL (65%)

================================================================================
✅ Scan completed at 2024-01-15 14:30:00
📁 Results saved to market_analysis.json
```

## ⚙️ Customization

### Adjust Confidence Thresholds
Edit `market_analyzer.py`:
```python
# In AlertSystem.check_alerts() method
if stock['confidence'] > 70:  # Change threshold (default: 70%)
```

### Add More Stocks
Edit `market_analyzer.py` in `scan_indian_market()`:
```python
nse_stocks = [
    'RELIANCE.NS', 'TCS.NS',  # Add your stocks here
    'YOUR_STOCK.NS'
]
```

### Change Scan Interval
```bash
python continuous_monitor.py --interval 15  # Scan every 15 minutes
```

## ⚠️ Important Disclaimers

### Realistic Expectations
- ❌ **No system can achieve 95% accuracy** - Even professional hedge funds achieve 55-65%
- ❌ **This is NOT financial advice** - Always do your own research
- ❌ **Past performance doesn't guarantee future results**
- ⚠️ **Free APIs have delays** - Indian market data may be 15 minutes delayed
- ⚠️ **Trading involves risk** - Never risk more than 1-2% per trade

### Data Sources
- **Yahoo Finance**: Free, may have 15-min delay for Indian markets
- **Binance API**: Real-time crypto data
- **Alpha Vantage**: Free tier has rate limits (5 calls/min, 500/day)

### Best Practices
1. ✅ Use this as a **screening tool**, not a decision maker
2. ✅ Verify signals with your own analysis
3. ✅ Always use stop-losses
4. ✅ Start with paper trading
5. ✅ Never invest money you can't afford to lose

## 🔧 Troubleshooting

### "Module not found" Error
```bash
pip install -r requirements.txt
```

### "Rate limit exceeded" Error
- Free APIs have limits. Wait a few minutes or reduce scan frequency
- Consider getting free API keys from Alpha Vantage

### No Data for Indian Stocks
- Yahoo Finance may have delays for NSE data
- Try running during market hours (9:15 AM - 3:30 PM IST)

### Telegram Not Working
- Ensure bot token and chat ID are correct
- Send a message to your bot first to activate it

## 📈 Advanced Usage

### Integrate with Your Broker
You can extend the system to place automatic orders:
```python
# Example pseudo-code
def execute_trade(signal):
    if signal['signal'] == 'BUY' and signal['confidence'] > 80:
        broker.place_order(
            symbol=signal['asset'],
            action='BUY',
            quantity=calculate_position_size()
        )
```

### Backtesting
Save historical signals and test performance:
```bash
# Run for a week, then analyze results
python analyze_performance.py
```

### Deploy on Cloud
Run 24/7 on cloud services:
- AWS EC2 (free tier available)
- Google Cloud
- DigitalOcean
- Raspberry Pi at home

## 🤝 Contributing

Feel free to:
- Add more technical indicators
- Support additional markets
- Improve alert systems
- Add backtesting capabilities

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review error messages carefully
3. Ensure all dependencies are installed

## 📄 License

This project is for **educational purposes only**. Not for commercial use without proper licensing.

---

**Remember**: Successful trading requires discipline, risk management, and continuous learning. This tool is designed to assist your analysis, not replace your judgment.

**Happy Trading! 📈**
