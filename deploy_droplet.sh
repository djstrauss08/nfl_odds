#!/bin/bash
# DigitalOcean Droplet Deployment Script
# Run this script on your DigitalOcean droplet to set up the NFL odds fetcher

set -e  # Exit on any error

echo "🌊 DigitalOcean NFL Odds Fetcher Deployment"
echo "=========================================="

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Please run as root (or use sudo)"
    exit 1
fi

# Update system
echo "📦 Updating system packages..."
apt update && apt upgrade -y

# Install dependencies
echo "🔧 Installing dependencies..."
apt install -y python3 python3-pip python3-venv git curl htop nano

# Get user input for configuration
echo ""
echo "🔐 Configuration Setup"
echo "====================="

read -p "Enter your sports betting API key: " API_KEY
read -p "Enter your DigitalOcean Spaces access key: " SPACES_ACCESS_KEY
read -p "Enter your DigitalOcean Spaces secret key: " SPACES_SECRET_KEY
read -p "Enter your Spaces bucket name: " BUCKET_NAME
read -p "Enter your Spaces region (e.g., nyc3, sfo3): " SPACES_REGION

# Clone repository
echo ""
echo "📥 Cloning repository..."
if [ -d "nfl_odds" ]; then
    echo "Directory exists, pulling latest changes..."
    cd nfl_odds
    git pull origin main
else
    git clone https://github.com/djstrauss08/nfl_odds.git
    cd nfl_odds
fi

# Create virtual environment
echo "🐍 Setting up Python environment..."
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env file
echo "📝 Creating .env configuration..."
cat > .env << EOF
# NFL Odds Fetcher Environment Variables
ODDS_API_KEY=$API_KEY
SPACES_ACCESS_KEY=$SPACES_ACCESS_KEY
SPACES_SECRET_KEY=$SPACES_SECRET_KEY
EOF

# Update config.json for DigitalOcean Spaces
echo "⚙️  Updating configuration..."
python3 << EOF
import json

# Load current config
with open('config.json', 'r') as f:
    config = json.load(f)

# Update Spaces configuration
config['spaces']['enabled'] = True
config['spaces']['bucket_name'] = '$BUCKET_NAME'
config['spaces']['region'] = '$SPACES_REGION'
config['spaces']['endpoint_url'] = 'https://$SPACES_REGION.digitaloceanspaces.com'
config['spaces']['cache_control'] = 'max-age=3600'

# Save updated config
with open('config.json', 'w') as f:
    json.dump(config, f, indent=2)

print("✅ Configuration updated successfully")
EOF

# Test the setup
echo ""
echo "🧪 Testing setup..."
source venv/bin/activate
python3 nfl_odds_fetcher.py

if [ $? -eq 0 ]; then
    echo "✅ Test successful! Your feed should be uploaded to Spaces."
    echo ""
    echo "🌐 Your feed URLs:"
    echo "   Main:     https://$BUCKET_NAME.$SPACES_REGION.digitaloceanspaces.com/nfl_odds.json"
    echo "   Minified: https://$BUCKET_NAME.$SPACES_REGION.digitaloceanspaces.com/nfl_odds.min.json"
else
    echo "❌ Test failed. Check the logs for errors."
    exit 1
fi

# Setup cron job
echo ""
echo "⏰ Setting up hourly cron job..."
CRON_JOB="0 * * * * cd $(pwd) && ./run_fetcher.sh >> cron.log 2>&1"

# Add to crontab
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✅ Cron job installed: Updates every hour at minute 0"

# Make scripts executable
chmod +x run_fetcher.sh install_cron.sh

# Create systemd service (optional but recommended)
echo ""
echo "🔧 Creating systemd service for better management..."
cat > /etc/systemd/system/nfl-odds-fetcher.service << EOF
[Unit]
Description=NFL Odds Fetcher
After=network.target

[Service]
Type=oneshot
User=root
WorkingDirectory=$(pwd)
ExecStart=$(pwd)/run_fetcher.sh
EnvironmentFile=$(pwd)/.env

[Install]
WantedBy=multi-user.target
EOF

# Create systemd timer
cat > /etc/systemd/system/nfl-odds-fetcher.timer << EOF
[Unit]
Description=Run NFL Odds Fetcher every hour
Requires=nfl-odds-fetcher.service

[Timer]
OnCalendar=hourly
Persistent=true

[Install]
WantedBy=timers.target
EOF

# Enable and start timer
systemctl daemon-reload
systemctl enable nfl-odds-fetcher.timer
systemctl start nfl-odds-fetcher.timer

echo ""
echo "🎉 Deployment Complete!"
echo "======================"
echo ""
echo "Your NFL odds fetcher is now:"
echo "✅ Installed and configured"
echo "✅ Running hourly via cron AND systemd timer"
echo "✅ Uploading to DigitalOcean Spaces"
echo "✅ Publicly accessible"
echo ""
echo "📊 Monitor your deployment:"
echo "   Status:       python3 status.py"
echo "   Logs:         tail -f nfl_odds_fetcher.log"
echo "   Cron logs:    tail -f cron.log"
echo "   Timer status: systemctl status nfl-odds-fetcher.timer"
echo ""
echo "🌐 Your live feed:"
echo "   https://$BUCKET_NAME.$SPACES_REGION.digitaloceanspaces.com/nfl_odds.json"
echo ""
echo "💰 Estimated cost: ~$11/month ($6 droplet + $5 spaces)"