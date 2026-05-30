#!/usr/bin/env python3
"""
Real-Time Notification System
Supports: Telegram, Email, Console alerts
"""

import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import json
import time
from typing import List, Dict, Optional


class TelegramNotifier:
    """Send alerts via Telegram Bot"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
    
    def send_message(self, message: str) -> bool:
        """Send message to Telegram"""
        try:
            url = f"{self.base_url}/sendMessage"
            data = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            response = requests.post(url, json=data, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"Telegram error: {e}")
            return False
    
    def send_alert(self, alert: Dict) -> bool:
        """Send trading alert"""
        message = f"""
🔔 <b>TRADING ALERT</b>

<b>Asset:</b> {alert.get('asset', 'N/A')}
<b>Signal:</b> {alert.get('type', 'N/A')}
<b>Price:</b> {alert.get('price', 'N/A')}
<b>Confidence:</b> {alert.get('confidence', 0)}%
<b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

⚠️ This is an automated alert. Always verify before trading.
        """
        return self.send_message(message.strip())


class EmailNotifier:
    """Send alerts via Email"""
    
    def __init__(self, smtp_server: str, smtp_port: int, 
                 sender_email: str, sender_password: str, 
                 recipient_email: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.recipient_email = recipient_email
    
    def send_alert(self, alert: Dict) -> bool:
        """Send trading alert via email"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = self.recipient_email
            msg['Subject'] = f"Trading Alert: {alert.get('type', '')} - {alert.get('asset', '')}"
            
            body = f"""
TRADING ALERT
=============

Asset: {alert.get('asset', 'N/A')}
Signal: {alert.get('type', 'N/A')}
Price: {alert.get('price', 'N/A')}
Confidence: {alert.get('confidence', 0)}%
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Recommendation:
{alert.get('message', 'No additional information')}

---
⚠️ DISCLAIMER: This is an automated alert for educational purposes only.
Always do your own research before making trading decisions.
Past performance does not guarantee future results.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            text = msg.as_string()
            server.sendmail(self.sender_email, self.recipient_email, text)
            server.quit()
            
            return True
        except Exception as e:
            print(f"Email error: {e}")
            return False


class ConsoleNotifier:
    """Display alerts in console with colors"""
    
    COLORS = {
        'BUY': '\033[92m',    # Green
        'SELL': '\033[91m',   # Red
        'HOLD': '\033[93m',   # Yellow
        'RESET': '\033[0m'
    }
    
    def send_alert(self, alert: Dict):
        """Display alert in console"""
        signal_type = alert.get('type', 'UNKNOWN')
        color = self.COLORS.get('BUY' if 'BUY' in signal_type else 'SELL' if 'SELL' in signal_type else 'HOLD')
        reset = self.COLORS['RESET']
        
        print("\n" + "=" * 80)
        print(f"{color}🔔 TRADING ALERT{reset}")
        print("=" * 80)
        print(f"  Asset: {alert.get('asset', 'N/A')}")
        print(f"  Signal: {color}{alert.get('type', 'N/A')}{reset}")
        print(f"  Price: {alert.get('price', 'N/A')}")
        print(f"  Confidence: {alert.get('confidence', 0)}%")
        print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"\n  Message: {alert.get('message', '')}")
        print("=" * 80)


class NotificationManager:
    """Manages multiple notification channels"""
    
    def __init__(self, config_file: str = 'notification_config.json'):
        self.config_file = config_file
        self.notifiers = []
        self.load_config()
    
    def load_config(self):
        """Load notification configuration"""
        try:
            with open(self.config_file, 'r') as f:
                config = json.load(f)
            
            # Setup Telegram
            if config.get('telegram', {}).get('enabled', False):
                tg_config = config['telegram']
                telegram = TelegramNotifier(
                    bot_token=tg_config['bot_token'],
                    chat_id=tg_config['chat_id']
                )
                self.notifiers.append(('telegram', telegram))
                print("✅ Telegram notifications enabled")
            
            # Setup Email
            if config.get('email', {}).get('enabled', False):
                email_config = config['email']
                email = EmailNotifier(
                    smtp_server=email_config['smtp_server'],
                    smtp_port=email_config['smtp_port'],
                    sender_email=email_config['sender_email'],
                    sender_password=email_config['sender_password'],
                    recipient_email=email_config['recipient_email']
                )
                self.notifiers.append(('email', email))
                print("✅ Email notifications enabled")
            
            # Always add console notifier
            self.notifiers.append(('console', ConsoleNotifier()))
            print("✅ Console notifications enabled")
            
        except FileNotFoundError:
            print("⚠️ Config file not found. Using console notifications only.")
            self.notifiers.append(('console', ConsoleNotifier()))
        except Exception as e:
            print(f"Error loading config: {e}")
            self.notifiers.append(('console', ConsoleNotifier()))
    
    def send_alert(self, alert: Dict):
        """Send alert through all configured channels"""
        for name, notifier in self.notifiers:
            try:
                if hasattr(notifier, 'send_alert'):
                    notifier.send_alert(alert)
            except Exception as e:
                print(f"Error sending via {name}: {e}")
    
    def send_bulk_alerts(self, alerts: List[Dict]):
        """Send multiple alerts"""
        for alert in alerts:
            self.send_alert(alert)
            time.sleep(1)  # Avoid rate limiting


def create_sample_config():
    """Create sample configuration file"""
    config = {
        "telegram": {
            "enabled": False,
            "bot_token": "YOUR_BOT_TOKEN_HERE",
            "chat_id": "YOUR_CHAT_ID_HERE"
        },
        "email": {
            "enabled": False,
            "smtp_server": "smtp.gmail.com",
            "smtp_port": 587,
            "sender_email": "your_email@gmail.com",
            "sender_password": "your_app_password",
            "recipient_email": "recipient_email@example.com"
        },
        "alert_settings": {
            "min_confidence": 70,
            "max_alerts_per_hour": 10,
            "quiet_hours": {
                "enabled": False,
                "start": "22:00",
                "end": "08:00"
            }
        }
    }
    
    with open('notification_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print("✅ Sample configuration created: notification_config.json")
    print("\n📝 To enable notifications:")
    print("1. Edit notification_config.json")
    print("2. Set 'enabled': true for telegram or email")
    print("3. Add your credentials")
    print("\n📱 For Telegram:")
    print("   - Create a bot via @BotFather on Telegram")
    print("   - Get your bot token")
    print("   - Get your chat ID via @userinfobot")
    print("\n📧 For Email (Gmail):")
    print("   - Enable 2FA on your Gmail")
    print("   - Generate an App Password")
    print("   - Use the App Password (not your regular password)")


if __name__ == "__main__":
    print("Notification System Setup")
    print("=" * 50)
    create_sample_config()
