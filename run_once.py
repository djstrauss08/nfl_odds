#!/usr/bin/env python3
"""
Quick test script to run the NFL odds fetcher once with your API key
This script will use your provided API key directly for testing
"""

import os
import tempfile
import json
import sys

# API key now stored securely in .env file
# This script will read from .env if available, or you can set ODDS_API_KEY environment variable

def main():
    """Run a quick test of the odds fetcher"""
    print("🏈 Testing NFL Odds Fetcher with your API key...")
    
    # Try to load API key from .env file or environment
    try:
        with open('.env', 'r') as f:
            for line in f:
                if line.startswith('ODDS_API_KEY='):
                    api_key = line.strip().split('=', 1)[1]
                    os.environ['ODDS_API_KEY'] = api_key
                    break
    except FileNotFoundError:
        if 'ODDS_API_KEY' not in os.environ:
            print("❌ No API key found. Please create .env file or set ODDS_API_KEY environment variable.")
            return False
    
    try:
        # Import and run the fetcher
        from nfl_odds_fetcher import NFLOddsFetcher
        
        print("✅ Successfully imported NFLOddsFetcher")
        
        # Create a temporary config for testing
        test_config = {
            "api": {
                "base_url": "https://api.the-odds-api.com/v4",
                "sport": "americanfootball_nfl",
                "regions": "us",
                "markets": "h2h,spreads,totals",
                "odds_format": "american",
                "date_format": "iso"
            },
            "output": {
                "filename": "test_nfl_odds.json",
                "minified_filename": "test_nfl_odds.min.json",
                "create_minified": True
            },
            "spaces": {
                "enabled": False
            },
            "sportsbooks": {
                "normalize_names": {
                    "draftkings": "DraftKings",
                    "fanduel": "FanDuel",
                    "betmgm": "BetMGM",
                    "caesars": "Caesars"
                }
            }
        }
        
        # Write temporary config
        with open('test_config.json', 'w') as f:
            json.dump(test_config, f, indent=2)
        
        print("✅ Created test configuration")
        
        # Run the fetcher
        fetcher = NFLOddsFetcher('test_config.json')
        print("✅ NFLOddsFetcher initialized successfully")
        
        success = fetcher.run()
        
        if success:
            print("🎉 SUCCESS! Odds fetched and saved to test_nfl_odds.json")
            
            # Show a sample of what was fetched
            if os.path.exists('test_nfl_odds.json'):
                with open('test_nfl_odds.json', 'r') as f:
                    data = json.load(f)
                
                print(f"\n📊 Fetched {len(data)} games")
                
                if data:
                    sample_game = data[0]
                    print(f"\n📋 Sample game:")
                    print(f"   {sample_game['away_team']} @ {sample_game['home_team']}")
                    print(f"   Game time: {sample_game['game_time']}")
                    
                    if 'consensus' in sample_game['odds']:
                        consensus = sample_game['odds']['consensus']
                        if 'spread' in consensus:
                            print(f"   Spread: {consensus['spread']}")
                        if 'moneyline' in consensus:
                            print(f"   Moneyline: {consensus['moneyline']}")
                        if 'total' in consensus:
                            print(f"   Total: {consensus['total']}")
                    
                    sportsbooks = list(sample_game['odds']['sportsbooks'].keys())
                    print(f"   Sportsbooks: {', '.join(sportsbooks)}")
        else:
            print("❌ Failed to fetch odds. Check the logs for details.")
        
        # Clean up test files
        for filename in ['test_config.json', 'test_nfl_odds.json', 'test_nfl_odds.min.json']:
            if os.path.exists(filename):
                os.remove(filename)
        
        return success
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure to install dependencies: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        # Remove the API key from environment for security
        if 'ODDS_API_KEY' in os.environ:
            del os.environ['ODDS_API_KEY']


if __name__ == "__main__":
    success = main()
    
    if success:
        print(f"\n🔐 IMPORTANT: Move your API key to .env file for security!")
        print("Run 'python3 setup.py' to set up the full system with proper security.")
    
    sys.exit(0 if success else 1)