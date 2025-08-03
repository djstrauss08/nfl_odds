#!/bin/bash
# NFL Odds Fetcher Runner Script
# This script activates the virtual environment and runs the odds fetcher

# Change to the script directory
cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

# Run the odds fetcher
echo "$(date): Starting NFL odds fetch..."
python3 nfl_odds_fetcher.py

# Check if successful
if [ $? -eq 0 ]; then
    echo "$(date): NFL odds fetch completed successfully"
    
    # Show file stats
    if [ -f "nfl_odds.json" ]; then
        GAMES=$(python3 -c "import json; data=json.load(open('nfl_odds.json')); print(len(data))")
        SIZE=$(du -h nfl_odds.json | cut -f1)
        echo "$(date): Generated $GAMES games, file size: $SIZE"
    fi
else
    echo "$(date): NFL odds fetch failed with exit code $?"
fi

echo "---"