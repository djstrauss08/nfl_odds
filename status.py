#!/usr/bin/env python3
"""
NFL Odds Fetcher Status Script
Shows current status and statistics of the odds fetcher
"""

import os
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def format_file_size(bytes_size):
    """Format file size in human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} TB"


def get_file_age(filepath):
    """Get how long ago a file was modified"""
    if not os.path.exists(filepath):
        return "File not found"
    
    mtime = os.path.getmtime(filepath)
    age_seconds = datetime.now().timestamp() - mtime
    
    if age_seconds < 60:
        return f"{int(age_seconds)} seconds ago"
    elif age_seconds < 3600:
        return f"{int(age_seconds/60)} minutes ago"
    elif age_seconds < 86400:
        return f"{int(age_seconds/3600)} hours ago"
    else:
        return f"{int(age_seconds/86400)} days ago"


def analyze_odds_data():
    """Analyze the current odds data"""
    if not os.path.exists('nfl_odds.json'):
        return None
    
    try:
        with open('nfl_odds.json', 'r') as f:
            data = json.load(f)
        
        if not data:
            return {"games": 0, "sportsbooks": set(), "last_updated": None}
        
        # Count unique sportsbooks across all games
        all_sportsbooks = set()
        for game in data:
            if 'odds' in game and 'sportsbooks' in game['odds']:
                all_sportsbooks.update(game['odds']['sportsbooks'].keys())
        
        # Get latest update time
        latest_update = None
        if data and 'last_updated' in data[0]:
            latest_update = data[0]['last_updated']
        
        return {
            "games": len(data),
            "sportsbooks": all_sportsbooks,
            "last_updated": latest_update,
            "sample_game": data[0] if data else None
        }
        
    except Exception as e:
        return {"error": str(e)}


def check_environment():
    """Check environment setup"""
    issues = []
    
    # Check for .env file
    if not os.path.exists('.env'):
        issues.append("❌ .env file not found")
    else:
        # Check if API key is set
        with open('.env', 'r') as f:
            env_content = f.read()
            if 'ODDS_API_KEY=' not in env_content or 'ODDS_API_KEY=\n' in env_content:
                issues.append("❌ ODDS_API_KEY not set in .env")
    
    # Check for virtual environment
    if not os.path.exists('venv'):
        issues.append("❌ Virtual environment (venv) not found")
    
    # Check for config file
    if not os.path.exists('config.json'):
        issues.append("❌ config.json not found")
    
    return issues


def main():
    """Main status function"""
    print("🏈 NFL Odds Fetcher Status")
    print("=" * 40)
    
    # Environment check
    print("\n📋 Environment Status:")
    issues = check_environment()
    if issues:
        for issue in issues:
            print(f"  {issue}")
        print("  Run setup.py to fix configuration issues")
    else:
        print("  ✅ Environment properly configured")
    
    # File status
    print("\n📁 File Status:")
    files = ['nfl_odds.json', 'nfl_odds.min.json', 'config.json', 'nfl_odds_fetcher.log']
    
    for filename in files:
        if os.path.exists(filename):
            size = format_file_size(os.path.getsize(filename))
            age = get_file_age(filename)
            print(f"  ✅ {filename} ({size}, {age})")
        else:
            print(f"  ❌ {filename} (not found)")
    
    # Odds data analysis
    print("\n📊 Data Analysis:")
    analysis = analyze_odds_data()
    
    if analysis is None:
        print("  ❌ No odds data found")
        print("  Run: python3 nfl_odds_fetcher.py")
    elif "error" in analysis:
        print(f"  ❌ Error reading data: {analysis['error']}")
    else:
        print(f"  🏈 Games: {analysis['games']}")
        print(f"  📱 Sportsbooks: {len(analysis['sportsbooks'])}")
        if analysis['sportsbooks']:
            print(f"     {', '.join(sorted(analysis['sportsbooks']))}")
        
        if analysis['last_updated']:
            print(f"  🕒 Last updated: {analysis['last_updated']}")
        
        if analysis['sample_game']:
            sample = analysis['sample_game']
            print(f"  📝 Sample: {sample['away_team']} @ {sample['home_team']}")
    
    # Cron status
    print("\n⏰ Automation Status:")
    try:
        import subprocess
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        if result.returncode == 0:
            cron_lines = [line for line in result.stdout.split('\n') 
                         if 'nfl' in line.lower() or 'odds' in line.lower()]
            if cron_lines:
                print("  ✅ Cron jobs found:")
                for line in cron_lines:
                    print(f"     {line}")
            else:
                print("  ⚠️  No NFL odds cron jobs found")
                print("     Run ./install_cron.sh to set up automation")
        else:
            print("  ❓ Cannot check cron status")
    except Exception:
        print("  ❓ Cannot check cron status")
    
    # Recent log entries
    print("\n📋 Recent Log Entries:")
    if os.path.exists('nfl_odds_fetcher.log'):
        try:
            with open('nfl_odds_fetcher.log', 'r') as f:
                lines = f.readlines()
            
            # Show last 5 lines
            for line in lines[-5:]:
                line = line.strip()
                if line:
                    if 'ERROR' in line:
                        print(f"  ❌ {line}")
                    elif 'INFO' in line:
                        print(f"  ℹ️  {line}")
                    else:
                        print(f"     {line}")
        except Exception as e:
            print(f"  ❌ Error reading log: {e}")
    else:
        print("  ❌ No log file found")
    
    print("\n" + "=" * 40)
    print("💡 Commands:")
    print("  python3 nfl_odds_fetcher.py    - Fetch odds now")
    print("  ./install_cron.sh              - Set up automation") 
    print("  tail -f nfl_odds_fetcher.log   - Monitor logs")
    print("  tail -f cron.log               - Monitor cron execution")


if __name__ == "__main__":
    main()