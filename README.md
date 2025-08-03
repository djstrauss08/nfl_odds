# NFL Odds Fetcher

A Python script that fetches NFL betting odds from sports betting APIs, calculates consensus averages across sportsbooks, and outputs structured JSON data. Includes automatic upload to DigitalOcean Spaces and scheduling capabilities.

## 🏈 Features

- **Secure API Integration**: Fetches odds from The Odds API with secure key management
- **Consensus Calculations**: Averages odds across multiple sportsbooks
- **JSON Output**: Clean, structured format for easy consumption
- **Cloud Upload**: Automatic sync to DigitalOcean Spaces (S3-compatible)
- **Automation Ready**: Built for scheduled execution via cron
- **Error Handling**: Robust error handling and logging
- **Configurable**: Easy configuration via JSON file

## 📋 Requirements

- Python 3.7+
- Sports betting odds API key (The Odds API recommended)
- DigitalOcean Spaces account (optional, for cloud hosting)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd "NFL Odds and Lines"
python3 setup.py
```

The setup script will:
- Install required dependencies
- Securely collect your API key
- Configure DigitalOcean Spaces (optional)
- Create example cron jobs

### 2. Test the Installation

```bash
python3 nfl_odds_fetcher.py
```

This will:
- Fetch current NFL odds
- Generate `nfl_odds.json` and `nfl_odds.min.json`
- Upload to DigitalOcean Spaces (if configured)

### 3. Set up Automation

Use the examples in `cron_examples.txt`:

```bash
# Edit your crontab
crontab -e

# Add a line like this (update the path):
*/5 * * * * cd /path/to/NFL\ Odds\ and\ Lines && /usr/bin/python3 nfl_odds_fetcher.py >> cron.log 2>&1
```

## 📁 Output Format

The script generates JSON in this structure:

```json
[
  {
    "game_id": "string",
    "home_team": "string", 
    "away_team": "string",
    "game_time": "ISO 8601 format",
    "odds": {
      "consensus": {
        "spread": {
          "home": -3.5,
          "away": 3.5
        },
        "moneyline": {
          "home": -160,
          "away": +140
        },
        "total": {
          "over": 47.5,
          "under": 47.5
        }
      },
      "sportsbooks": {
        "DraftKings": {
          "spread": { "home": -3.5, "away": 3.5 },
          "moneyline": { "home": -160, "away": +140 },
          "total": { "over": 47.5, "under": 47.5 }
        }
      }
    },
    "last_updated": "ISO 8601 format"
  }
]
```

## ⚙️ Configuration

### Environment Variables (.env)

```bash
# Required
ODDS_API_KEY=your_api_key_here

# Optional (for DigitalOcean Spaces)
SPACES_ACCESS_KEY=your_spaces_access_key
SPACES_SECRET_KEY=your_spaces_secret_key
```

### Configuration File (config.json)

Key settings:

```json
{
  "api": {
    "sport": "americanfootball_nfl",
    "regions": "us",
    "markets": "h2h,spreads,totals"
  },
  "spaces": {
    "enabled": true,
    "bucket_name": "your-bucket-name",
    "cache_control": "max-age=300"
  }
}
```

## 🔧 Advanced Usage

### Custom Configuration

```bash
python3 nfl_odds_fetcher.py --config custom_config.json
```

### Verbose Logging

```bash
python3 nfl_odds_fetcher.py --verbose
```

### Different Sports

Modify `config.json`:

```json
{
  "api": {
    "sport": "americanfootball_ncaaf"  // College Football
  }
}
```

## 📊 Consensus Calculations

The script calculates consensus odds by:

1. **Spreads & Totals**: Simple arithmetic mean across all sportsbooks
2. **Moneylines**: Converts to implied probabilities, averages them, then converts back to American odds

This provides more accurate consensus than simple arithmetic means for moneylines.

## 🌐 DigitalOcean Spaces Setup

1. Create a DigitalOcean Spaces bucket
2. Generate API keys in your DO account
3. Update `.env` with your credentials
4. Set `"enabled": true` in config.json
5. Your JSON files will be publicly accessible at:
   `https://bucket-name.region.digitaloceanspaces.com/nfl_odds.json`

## 📅 Scheduling Options

### Cron (Linux/macOS)

```bash
# Every 5 minutes during NFL season
*/5 * * 9-12,1-2 * cd /path/to/project && python3 nfl_odds_fetcher.py

# Every 15 minutes
*/15 * * * * cd /path/to/project && python3 nfl_odds_fetcher.py
```

### GitHub Actions

Create `.github/workflows/fetch-odds.yml`:

```yaml
name: Fetch NFL Odds
on:
  schedule:
    - cron: '*/5 * * * *'  # Every 5 minutes
  workflow_dispatch:

jobs:
  fetch:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      - run: pip install -r requirements.txt
      - run: python3 nfl_odds_fetcher.py
        env:
          ODDS_API_KEY: ${{ secrets.ODDS_API_KEY }}
          SPACES_ACCESS_KEY: ${{ secrets.SPACES_ACCESS_KEY }}
          SPACES_SECRET_KEY: ${{ secrets.SPACES_SECRET_KEY }}
```

### systemd Timer (Linux)

Create `/etc/systemd/system/nfl-odds.service`:

```ini
[Unit]
Description=NFL Odds Fetcher

[Service]
Type=oneshot
User=your-user
WorkingDirectory=/path/to/project
ExecStart=/usr/bin/python3 nfl_odds_fetcher.py
EnvironmentFile=/path/to/project/.env
```

Create `/etc/systemd/system/nfl-odds.timer`:

```ini
[Unit]
Description=Run NFL Odds Fetcher every 5 minutes

[Timer]
OnCalendar=*:0/5
Persistent=true

[Install]
WantedBy=timers.target
```

Enable with:
```bash
sudo systemctl enable nfl-odds.timer
sudo systemctl start nfl-odds.timer
```

## 🐛 Troubleshooting

### Common Issues

1. **API Key Error**: Check `.env` file and API key validity
2. **Import Errors**: Run `pip install -r requirements.txt`
3. **Permission Denied**: Check file permissions and paths in cron jobs
4. **Spaces Upload Fails**: Verify credentials and bucket name

### Logs

Check `nfl_odds_fetcher.log` for detailed execution logs.

### Testing

```bash
# Test API connection
python3 -c "from nfl_odds_fetcher import NFLOddsFetcher; f = NFLOddsFetcher(); print('✅ Setup OK' if f.api_key else '❌ No API key')"

# Test with verbose output
python3 nfl_odds_fetcher.py --verbose
```

## 📈 Monitoring

- Monitor `nfl_odds_fetcher.log` for errors
- Check file timestamps: `ls -la nfl_odds*.json`
- Verify Spaces uploads in your DO console
- Use `cron.log` for cron job monitoring

## 🔒 Security Notes

- API keys are stored in `.env` (git-ignored)
- Never commit credentials to version control
- Use environment variables in production
- Restrict Spaces bucket permissions as needed

## 📝 License

This project is provided as-is for personal/educational use. Ensure compliance with your odds data provider's terms of service.

## 🤝 Support

For issues:
1. Check the troubleshooting section
2. Review logs in `nfl_odds_fetcher.log`
3. Verify your API key and configuration
4. Test with `--verbose` flag for detailed output