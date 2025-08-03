#!/bin/bash
# Install cron job for NFL Odds Fetcher

# Get the current directory
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)

echo "🏈 NFL Odds Fetcher - Cron Installation"
echo "======================================"
echo "Current directory: $SCRIPT_DIR"
echo ""

# Make run_fetcher.sh executable
chmod +x "$SCRIPT_DIR/run_fetcher.sh"

echo "Select update frequency:"
echo "1) Every 5 minutes (recommended for live betting)"
echo "2) Every 15 minutes (moderate frequency)"
echo "3) Every 30 minutes (conservative)"
echo "4) Every hour"
echo "5) Custom interval"

read -p "Enter choice (1-5): " choice

case $choice in
    1) CRON_EXPR="*/5 * * * *" ;;
    2) CRON_EXPR="*/15 * * * *" ;;
    3) CRON_EXPR="*/30 * * * *" ;;
    4) CRON_EXPR="0 * * * *" ;;
    5) 
        echo "Enter cron expression (e.g., '*/10 * * * *' for every 10 minutes):"
        read -p "Cron expression: " CRON_EXPR
        ;;
    *) 
        echo "Invalid choice. Exiting."
        exit 1
        ;;
esac

# Create the cron job entry
CRON_JOB="$CRON_EXPR cd \"$SCRIPT_DIR\" && ./run_fetcher.sh >> cron.log 2>&1"

echo ""
echo "The following cron job will be added:"
echo "$CRON_JOB"
echo ""

read -p "Proceed? (y/n): " confirm
if [[ $confirm == [yY] || $confirm == [yY][eE][sS] ]]; then
    # Add to crontab
    (crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -
    
    if [ $? -eq 0 ]; then
        echo "✅ Cron job installed successfully!"
        echo ""
        echo "To view your cron jobs: crontab -l"
        echo "To remove this job later: crontab -e"
        echo "Monitor execution: tail -f $SCRIPT_DIR/cron.log"
    else
        echo "❌ Failed to install cron job"
        exit 1
    fi
else
    echo "Installation cancelled."
fi