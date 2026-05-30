#!/usr/bin/env python3
"""
Continuous Real-Time Market Monitor
Runs 24/7 scanning for trading opportunities with alerts
"""

import time
import json
from datetime import datetime, timedelta
from market_analyzer import MarketScanner, AlertSystem
from notification_system import NotificationManager
import schedule


class ContinuousMonitor:
    """Continuous market monitoring system"""
    
    def __init__(self, scan_interval_minutes: int = 5):
        self.scanner = MarketScanner()
        self.alert_system = AlertSystem()
        self.notification_manager = NotificationManager()
        self.scan_interval = scan_interval_minutes
        self.last_alerts = []
        self.alert_history = []
        self.max_history = 100
        
    def run_scan(self):
        """Execute a single market scan"""
        print(f"\n{'='*80}")
        print(f"🔄 Market Scan Started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}\n")
        
        try:
            # Perform market scan
            results = self.scanner.full_market_scan()
            
            # Generate alerts
            new_alerts = self.alert_system.check_alerts(results)
            
            # Filter out duplicate alerts
            unique_alerts = []
            for alert in new_alerts:
                alert_key = f"{alert['type']}_{alert['asset']}"
                if alert_key not in [f"{a['type']}_{a['asset']}" for a in self.last_alerts[-10:]]:
                    unique_alerts.append(alert)
            
            # Send notifications for unique alerts
            if unique_alerts:
                print(f"\n🔔 Found {len(unique_alerts)} new trading opportunities!")
                self.notification_manager.send_bulk_alerts(unique_alerts)
                
                # Add to history
                self.alert_history.extend(unique_alerts)
                if len(self.alert_history) > self.max_history:
                    self.alert_history = self.alert_history[-self.max_history:]
            else:
                print("\n✅ No new high-confidence opportunities found.")
            
            # Update last alerts
            self.last_alerts = new_alerts
            
            # Save scan results
            self.save_results(results)
            
            print(f"\n✅ Scan completed successfully.")
            
        except Exception as e:
            print(f"\n❌ Error during scan: {e}")
            import traceback
            traceback.print_exc()
    
    def save_results(self, results: dict):
        """Save scan results to file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'scan_result_{timestamp}.json'
        
        try:
            import numpy as np
            import pandas as pd
            
            def convert(obj):
                if isinstance(obj, (np.int64, np.int32)):
                    return int(obj)
                elif isinstance(obj, (np.float64, np.float32)):
                    return float(obj)
                elif isinstance(obj, pd.Timestamp):
                    return obj.isoformat()
                return obj
            
            with open(filename, 'w') as f:
                json_results = json.loads(json.dumps(results, default=convert))
                json.dump(json_results, f, indent=2)
            
            # Also update latest results file
            with open('latest_scan.json', 'w') as f:
                json.dump(json_results, f, indent=2)
                
        except Exception as e:
            print(f"Error saving results: {e}")
    
    def display_summary(self):
        """Display summary of recent alerts"""
        if not self.alert_history:
            print("\n📊 No alerts generated yet.")
            return
        
        print("\n" + "="*80)
        print("📈 RECENT TRADING ALERTS SUMMARY")
        print("="*80)
        
        # Count by type
        buy_count = sum(1 for a in self.alert_history if 'BUY' in a['type'])
        sell_count = sum(1 for a in self.alert_history if 'SELL' in a['type'])
        
        print(f"\nTotal Alerts: {len(self.alert_history)}")
        print(f"🟢 Buy Signals: {buy_count}")
        print(f"🔴 Sell Signals: {sell_count}")
        
        # Show last 5 alerts
        print("\nLast 5 Alerts:")
        for alert in self.alert_history[-5:]:
            emoji = '🟢' if 'BUY' in alert['type'] else '🔴'
            print(f"  {emoji} {alert['asset']}: {alert['type']} @ {alert['price']} ({alert['confidence']}%)")
        
        print("="*80)
    
    def run_continuous(self):
        """Run continuous monitoring"""
        print("""
        ╔═══════════════════════════════════════════════════════════════╗
        ║         🚀 CONTINUOUS MARKET MONITORING STARTED              ║
        ║                                                               ║
        ║  This system will scan the market every {} minutes.           ║
        ║  Press Ctrl+C to stop.                                        ║
        ║                                                               ║
        ║  Monitored Markets:                                           ║
        ║  ✅ Indian Stocks & Indices (NIFTY, SENSEX, BANKNIFTY)       ║
        ║  ✅ Commodities (Gold, Silver, Crude, Metals)                ║
        ║  ✅ Forex (All Major Pairs)                                   ║
        ║  ✅ Cryptocurrency (Top 15 Coins)                             ║
        ║  ✅ Global Indices (US, Europe, Asia)                         ║
        ╚═══════════════════════════════════════════════════════════════╝
        """.format(self.scan_interval))
        
        # Run initial scan
        self.run_scan()
        
        # Schedule regular scans
        schedule.every(self.scan_interval).minutes.do(self.run_scan)
        
        # Display summary every hour
        schedule.every().hour.do(self.display_summary)
        
        # Keep running
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n⚠️ Monitoring stopped by user.")
            self.display_summary()
            print("\n💾 Final results saved.")


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Continuous Market Monitor')
    parser.add_argument('--interval', type=int, default=5, 
                       help='Scan interval in minutes (default: 5)')
    parser.add_argument('--once', action='store_true',
                       help='Run only one scan and exit')
    
    args = parser.parse_args()
    
    monitor = ContinuousMonitor(scan_interval_minutes=args.interval)
    
    if args.once:
        monitor.run_scan()
        monitor.display_summary()
    else:
        monitor.run_continuous()


if __name__ == "__main__":
    main()
