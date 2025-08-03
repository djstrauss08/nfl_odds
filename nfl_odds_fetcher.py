#!/usr/bin/env python3
"""
NFL Betting Odds Fetcher
Fetches NFL odds from sports betting API and generates structured JSON output
"""

import os
import json
import logging
import statistics
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
import requests
import boto3
from botocore.exceptions import ClientError
import argparse


class NFLOddsFetcher:
    def __init__(self, config_file: str = "config.json"):
        self.config = self.load_config(config_file)
        self.load_env_file()  # Load .env file if it exists
        self.api_key = os.getenv('ODDS_API_KEY')
        self.setup_logging()
        
        if not self.api_key:
            raise ValueError("ODDS_API_KEY environment variable not found!")
    
    def load_env_file(self):
        """Load environment variables from .env file"""
        try:
            with open('.env', 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key] = value
        except FileNotFoundError:
            pass  # .env file is optional
    
    def load_config(self, config_file: str) -> Dict:
        """Load configuration from JSON file"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning(f"Config file {config_file} not found, using defaults")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict:
        """Return default configuration"""
        return {
            "api": {
                "base_url": "https://api.the-odds-api.com/v4",
                "sport": "americanfootball_nfl",
                "regions": "us",
                "markets": "h2h,spreads,totals",
                "odds_format": "american",
                "date_format": "iso"
            },
            "output": {
                "filename": "nfl_odds.json",
                "minified_filename": "nfl_odds.min.json",
                "create_minified": True
            },
            "spaces": {
                "enabled": False,
                "bucket_name": "",
                "region": "nyc3",
                "endpoint_url": "https://nyc3.digitaloceanspaces.com",
                "cache_control": "max-age=300"
            },
            "sportsbooks": {
                "normalize_names": {
                    "draftkings": "DraftKings",
                    "fanduel": "FanDuel",
                    "betmgm": "BetMGM",
                    "caesars": "Caesars",
                    "pointsbet": "PointsBet",
                    "bet365": "Bet365",
                    "wynnbet": "WynnBET",
                    "barstool": "Barstool"
                }
            }
        }
    
    def setup_logging(self):
        """Configure logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('nfl_odds_fetcher.log'),
                logging.StreamHandler()
            ]
        )
    
    def fetch_odds(self) -> Optional[List[Dict]]:
        """Fetch NFL odds from the API"""
        url = f"{self.config['api']['base_url']}/sports/{self.config['api']['sport']}/odds"
        
        params = {
            'apiKey': self.api_key,
            'regions': self.config['api']['regions'],
            'markets': self.config['api']['markets'],
            'oddsFormat': self.config['api']['odds_format'],
            'dateFormat': self.config['api']['date_format']
        }
        
        try:
            logging.info("Fetching NFL odds from API...")
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            logging.info(f"Successfully fetched {len(data)} games")
            return data
            
        except requests.exceptions.RequestException as e:
            logging.error(f"API request failed: {e}")
            return None
        except json.JSONDecodeError as e:
            logging.error(f"Failed to parse API response: {e}")
            return None
    
    def normalize_sportsbook_name(self, book_name: str) -> str:
        """Normalize sportsbook names for consistency"""
        normalized = self.config['sportsbooks']['normalize_names'].get(
            book_name.lower().replace(' ', '').replace('-', ''), 
            book_name
        )
        return normalized
    
    def round_to_half(self, value: float) -> float:
        """Round a value to the nearest 0.5 increment (like real NFL spreads)"""
        return round(value * 2) / 2
    
    def calculate_moneyline_consensus(self, moneylines: List[int]) -> int:
        """Calculate consensus moneyline by converting to probabilities and back"""
        if not moneylines:
            return 0
        
        # Convert American odds to implied probabilities
        probabilities = []
        for ml in moneylines:
            if ml > 0:
                prob = 100 / (ml + 100)
            else:
                prob = abs(ml) / (abs(ml) + 100)
            probabilities.append(prob)
        
        # Average the probabilities
        avg_prob = statistics.mean(probabilities)
        
        # Convert back to American odds
        if avg_prob >= 0.5:
            return int(-(avg_prob * 100) / (1 - avg_prob))
        else:
            return int((100 - avg_prob * 100) / avg_prob)
    
    def calculate_consensus_odds(self, sportsbooks_data: Dict) -> Dict:
        """Calculate consensus odds across all sportsbooks"""
        spreads_home = []
        spreads_away = []
        moneylines_home = []
        moneylines_away = []
        totals_over = []
        totals_under = []
        
        for book_data in sportsbooks_data.values():
            if 'spread' in book_data:
                if 'home' in book_data['spread']:
                    spreads_home.append(book_data['spread']['home'])
                if 'away' in book_data['spread']:
                    spreads_away.append(book_data['spread']['away'])
            
            if 'moneyline' in book_data:
                if 'home' in book_data['moneyline']:
                    moneylines_home.append(book_data['moneyline']['home'])
                if 'away' in book_data['moneyline']:
                    moneylines_away.append(book_data['moneyline']['away'])
            
            if 'total' in book_data:
                if 'over' in book_data['total']:
                    totals_over.append(book_data['total']['over'])
                if 'under' in book_data['total']:
                    totals_under.append(book_data['total']['under'])
        
        consensus = {}
        
        # Calculate spread consensus (rounded to nearest 0.5 like real spreads)
        if spreads_home and spreads_away:
            consensus['spread'] = {
                'home': self.round_to_half(statistics.mean(spreads_home)),
                'away': self.round_to_half(statistics.mean(spreads_away))
            }
        
        # Calculate moneyline consensus
        if moneylines_home and moneylines_away:
            consensus['moneyline'] = {
                'home': self.calculate_moneyline_consensus(moneylines_home),
                'away': self.calculate_moneyline_consensus(moneylines_away)
            }
        
        # Calculate total consensus
        if totals_over and totals_under:
            consensus['total'] = {
                'over': round(statistics.mean(totals_over), 1),
                'under': round(statistics.mean(totals_under), 1)
            }
        
        return consensus
    
    def process_game_data(self, game: Dict) -> Dict:
        """Process a single game's data into our desired format"""
        game_data = {
            'game_id': game['id'],
            'home_team': game['home_team'],
            'away_team': game['away_team'],
            'game_time': game['commence_time'],
            'odds': {
                'consensus': {},
                'sportsbooks': {}
            },
            'last_updated': datetime.now(timezone.utc).isoformat()
        }
        
        # Process each bookmaker's odds
        for bookmaker in game.get('bookmakers', []):
            book_name = self.normalize_sportsbook_name(bookmaker['title'])
            book_odds = {}
            
            for market in bookmaker.get('markets', []):
                market_key = market['key']
                outcomes = market.get('outcomes', [])
                
                if market_key == 'h2h':  # Moneyline
                    moneyline = {}
                    for outcome in outcomes:
                        team_key = 'home' if outcome['name'] == game['home_team'] else 'away'
                        moneyline[team_key] = outcome['price']
                    if moneyline:
                        book_odds['moneyline'] = moneyline
                
                elif market_key == 'spreads':  # Point spread
                    spread = {}
                    for outcome in outcomes:
                        team_key = 'home' if outcome['name'] == game['home_team'] else 'away'
                        spread[team_key] = outcome['point']
                    if spread:
                        book_odds['spread'] = spread
                
                elif market_key == 'totals':  # Over/Under
                    total = {}
                    for outcome in outcomes:
                        if outcome['name'] == 'Over':
                            total['over'] = outcome['point']
                        elif outcome['name'] == 'Under':
                            total['under'] = outcome['point']
                    if total:
                        book_odds['total'] = total
            
            if book_odds:
                game_data['odds']['sportsbooks'][book_name] = book_odds
        
        # Calculate consensus odds
        if game_data['odds']['sportsbooks']:
            game_data['odds']['consensus'] = self.calculate_consensus_odds(
                game_data['odds']['sportsbooks']
            )
        
        return game_data
    
    def process_all_games(self, raw_data: List[Dict]) -> List[Dict]:
        """Process all games data"""
        processed_games = []
        
        for game in raw_data:
            try:
                processed_game = self.process_game_data(game)
                processed_games.append(processed_game)
            except Exception as e:
                logging.error(f"Error processing game {game.get('id', 'unknown')}: {e}")
                continue
        
        return processed_games
    
    def save_json_files(self, data: List[Dict]):
        """Save data to JSON files"""
        # Save main file
        filename = self.config['output']['filename']
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2, sort_keys=True)
        logging.info(f"Saved {len(data)} games to {filename}")
        
        # Save minified version if enabled
        if self.config['output']['create_minified']:
            minified_filename = self.config['output']['minified_filename']
            with open(minified_filename, 'w') as f:
                json.dump(data, f, separators=(',', ':'), sort_keys=True)
            logging.info(f"Saved minified version to {minified_filename}")
    
    def upload_to_spaces(self, data: List[Dict]):
        """Upload JSON files to DigitalOcean Spaces"""
        if not self.config['spaces']['enabled']:
            logging.info("DigitalOcean Spaces upload disabled in config")
            return
        
        try:
            # Initialize Spaces client
            session = boto3.session.Session()
            client = session.client('s3',
                region_name=self.config['spaces']['region'],
                endpoint_url=self.config['spaces']['endpoint_url'],
                aws_access_key_id=os.getenv('SPACES_ACCESS_KEY'),
                aws_secret_access_key=os.getenv('SPACES_SECRET_KEY')
            )
            
            bucket_name = self.config['spaces']['bucket_name']
            cache_control = self.config['spaces']['cache_control']
            
            # Upload main file
            main_filename = self.config['output']['filename']
            client.upload_file(
                main_filename, 
                bucket_name, 
                main_filename,
                ExtraArgs={
                    'ContentType': 'application/json',
                    'CacheControl': cache_control,
                    'ACL': 'public-read'
                }
            )
            logging.info(f"Uploaded {main_filename} to DigitalOcean Spaces")
            
            # Upload minified file if it exists
            if self.config['output']['create_minified']:
                minified_filename = self.config['output']['minified_filename']
                if os.path.exists(minified_filename):
                    client.upload_file(
                        minified_filename,
                        bucket_name,
                        minified_filename,
                        ExtraArgs={
                            'ContentType': 'application/json',
                            'CacheControl': cache_control,
                            'ACL': 'public-read'
                        }
                    )
                    logging.info(f"Uploaded {minified_filename} to DigitalOcean Spaces")
            
        except ClientError as e:
            logging.error(f"Failed to upload to DigitalOcean Spaces: {e}")
        except Exception as e:
            logging.error(f"Unexpected error during upload: {e}")
    
    def run(self):
        """Main execution method"""
        logging.info("Starting NFL odds fetch process...")
        
        # Fetch raw data from API
        raw_data = self.fetch_odds()
        if not raw_data:
            logging.error("Failed to fetch odds data")
            return False
        
        # Process the data
        processed_data = self.process_all_games(raw_data)
        if not processed_data:
            logging.error("No games were successfully processed")
            return False
        
        # Save to files
        self.save_json_files(processed_data)
        
        # Upload to DigitalOcean Spaces
        self.upload_to_spaces(processed_data)
        
        logging.info("NFL odds fetch process completed successfully")
        return True


def main():
    parser = argparse.ArgumentParser(description='Fetch NFL betting odds and generate JSON output')
    parser.add_argument('--config', default='config.json', help='Configuration file path')
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        fetcher = NFLOddsFetcher(args.config)
        success = fetcher.run()
        exit(0 if success else 1)
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        exit(1)


if __name__ == "__main__":
    main()