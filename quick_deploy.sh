#!/bin/bash
# Quick deployment script for DigitalOcean
# This script can be run directly on a fresh Ubuntu droplet

echo "🚀 Quick Deploy NFL Odds Fetcher to DigitalOcean"
echo "================================================"

# Check if git is installed, if not install it
if ! command -v git &> /dev/null; then
    echo "📦 Installing git..."
    apt update && apt install -y git
fi

# Download and run the full deployment script
echo "📥 Downloading deployment script..."
curl -sL https://raw.githubusercontent.com/djstrauss08/nfl_odds/main/deploy_droplet.sh -o deploy_droplet.sh

# Make it executable
chmod +x deploy_droplet.sh

# Run the deployment
echo "🌊 Starting deployment..."
./deploy_droplet.sh

echo "✅ Quick deployment complete!"