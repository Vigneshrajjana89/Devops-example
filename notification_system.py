#!/usr/bin/env python3
"""
Notification System for Market Alerts
Supports: Telegram, Email, Console Notifications
"""

import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import json
import os
from typing import Dict, List

class NotificationManager:
    def __init__(self):
        self.config_file = '/workspace/notification_config.json'
        self.config = self.load_config()
    
    def load_config(self) -> Dict:
        """Load notification configuration"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            # Create default config
            default_config = {
                'telegram': {
                    'enabled': False,
                    'bot_token': 'YOUR_BOT_TOKEN',
                    'chat_id': 'YOUR_CHAT_ID'
                },
                'email': {
                    'enabled': False,
                    'smtp_server': 'smtp.gmail.com',
                    'smtp_port': 587,
                    'sender_email': 'your_email@gmail.com',
                    'sender_password': 'your_app_password',
                    'recipient_email': 'recipient@example.com'
                },
                'console': {
                    'enabled': True
                }
            }
            self.save_config(default_config)
            return default_config
    
    def save_config(self, config: Dict):
        """Save notification configuration"""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    def send_telegram(self, message: str) -> bool:
        """Send alert via Telegram"""
        if not self.config['telegram']['enabled']:
            return False
        
        try:
            token = self.config['telegram']['bot_token']
            chat_id = self.config['telegram']['chat_id']
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            
            data = {
                'chat_id': chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=data, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Telegram error: {e}")
            return False
    
    def send_email(self, subject: str, message: str) -> bool:
        """Send alert via Email"""
        if not self.config['email']['enabled']:
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.config['email']['sender_email']
            msg['To'] = self.config['email']['recipient_email']
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'html'))
            
            server = smtplib.SMTP(
                self.config['email']['smtp_server'],
                self.config['email']['smtp_port']
            )
            server.starttls()
            server.login(
                self.config['email']['sender_email'],
                self.config['email']['sender_password']
            )
            server.send_message(msg)
            server.quit()
            
            return True
        except Exception as e:
            print(f"❌ Email error: {e}")
            return False
    
    def send_console(self, signal: Dict):
        """Print alert to console"""
        if not self.config['console']['enabled']:
            return
        
        emoji = {'BUY': '🟢', 'SELL': '🔴', 'HOLD': '🟡'}
        
        print("\n" + "!"*80)
        print(f"{emoji.get(signal['signal'], '')} ALERT: {signal['symbol']} - {signal['signal']}")
        print("!"*80)
        print(f"Time: {signal['timestamp']}")
        print(f"Price: ₹{signal['price']} ({signal['change_pct']:+.2f}%)")
        print(f"Confidence: {signal['confidence']}%")
        print(f"RSI: {signal['rsi']} | MACD: {signal['macd']} | ADX: {signal['adx']}")
        
        if signal['reasons']:
            print("\nKey Reasons:")
            for reason in signal['reasons']:
                print(f"  • {reason}")
        
        print("!"*80 + "\n")
    
    def send_alert(self, signal: Dict):
        """Send alert through all configured channels"""
        # Format message
        emoji = {'BUY': '🟢', 'SELL': '🔴', 'HOLD': '🟡'}
        
        message_html = f"""
<h2>{emoji.get(signal['signal'], '')} {signal['symbol']} - {signal['signal']} SIGNAL</h2>
<p><strong>Time:</strong> {signal['timestamp']}</p>
<p><strong>Price:</strong> ₹{signal['price']} ({signal['change_pct']:+.2f}%)</p>
<p><strong>Confidence:</strong> {signal['confidence']}%</p>
<p><strong>Indicators:</strong></p>
<ul>
    <li>RSI: {signal['rsi']}</li>
    <li>MACD: {signal['macd']}</li>
    <li>ADX: {signal['adx']}</li>
    <li>Volume Ratio: {signal['volume_ratio']}x</li>
</ul>
<p><strong>Key Reasons:</strong></p>
<ul>
"""
        for reason in signal['reasons']:
            message_html += f"    <li>{reason}</li>\n"
        
        message_html += """
</ul>
<p><em>⚠️ Disclaimer: This is for educational purposes only. Always do your own research.</em></p>
"""
        
        message_text = f"""
{emoji.get(signal['signal'], '')} {signal['symbol']} - {signal['signal']} SIGNAL

Time: {signal['timestamp']}
Price: ₹{signal['price']} ({signal['change_pct']:+.2f}%)
Confidence: {signal['confidence']}%

Indicators:
- RSI: {signal['rsi']}
- MACD: {signal['macd']}
- ADX: {signal['adx']}
- Volume Ratio: {signal['volume_ratio']}x

Key Reasons:
"""
        for reason in signal['reasons']:
            message_text += f"• {reason}\n"
        
        message_text += "\n⚠️ Disclaimer: This is for educational purposes only."
        
        # Send through all channels
        if self.config['console']['enabled']:
            self.send_console(signal)
        
        if self.config['telegram']['enabled']:
            self.send_telegram(message_html)
        
        if self.config['email']['enabled']:
            subject = f"{emoji.get(signal['signal'], '')} {signal['symbol']} - {signal['signal']} Signal"
            self.send_email(subject, message_html)


def setup_notifications():
    """Interactive setup for notifications"""
    manager = NotificationManager()
    
    print("\n" + "="*80)
    print("📬 NOTIFICATION SETUP")
    print("="*80)
    
    # Telegram Setup
    print("\n📱 TELEGRAM SETUP")
    tg_choice = input("Enable Telegram notifications? (y/n): ").strip().lower()
    
    if tg_choice == 'y':
        bot_token = input("Enter your Telegram Bot Token: ").strip()
        chat_id = input("Enter your Chat ID: ").strip()
        
        manager.config['telegram']['enabled'] = True
        manager.config['telegram']['bot_token'] = bot_token
        manager.config['telegram']['chat_id'] = chat_id
        
        # Test Telegram
        test_msg = "✅ Market Analyzer connected successfully!"
        if manager.send_telegram(test_msg):
            print("✓ Telegram test message sent successfully!")
        else:
            print("✗ Failed to send Telegram message. Check your credentials.")
            manager.config['telegram']['enabled'] = False
    
    # Email Setup
    print("\n📧 EMAIL SETUP")
    email_choice = input("Enable Email notifications? (y/n): ").strip().lower()
    
    if email_choice == 'y':
        smtp_server = input("SMTP Server (e.g., smtp.gmail.com): ").strip()
        smtp_port = input("SMTP Port (default 587): ").strip() or "587"
        sender_email = input("Sender Email: ").strip()
        sender_password = input("App Password: ").strip()
        recipient_email = input("Recipient Email: ").strip()
        
        manager.config['email']['enabled'] = True
        manager.config['email']['smtp_server'] = smtp_server
        manager.config['email']['smtp_port'] = int(smtp_port)
        manager.config['email']['sender_email'] = sender_email
        manager.config['email']['sender_password'] = sender_password
        manager.config['email']['recipient_email'] = recipient_email
        
        # Test Email
        test_subject = "Market Analyzer Test"
        test_body = "<h2>✅ Market Analyzer connected successfully!</h2>"
        
        if manager.send_email(test_subject, test_body):
            print("✓ Email test sent successfully!")
        else:
            print("✗ Failed to send email. Check your credentials.")
            manager.config['email']['enabled'] = False
    
    # Save configuration
    manager.save_config(manager.config)
    
    print("\n✅ Configuration saved!")
    print("\n💡 To get Telegram Bot Token:")
    print("   1. Message @BotFather on Telegram")
    print("   2. Send /newbot and follow instructions")
    print("   3. Copy the token provided")
    print("\n💡 To get Chat ID:")
    print("   1. Message @userinfobot on Telegram")
    print("   2. It will reply with your Chat ID")
    
    return manager


if __name__ == "__main__":
    setup_notifications()
