# DigitalOcean Deployment Guide

## 🌊 Deploy NFL Odds Fetcher to DigitalOcean

This guide walks you through deploying your NFL odds fetcher to run every hour on DigitalOcean infrastructure.

---

## 📋 Prerequisites

- DigitalOcean account
- Your sports betting API key
- GitHub repository with your code

---

## 🗄️ Step 1: Create DigitalOcean Spaces Bucket

1. **Login to DigitalOcean Console**
   - Go to [cloud.digitalocean.com](https://cloud.digitalocean.com)

2. **Create Spaces Bucket**
   - Navigate to **Spaces** in the left sidebar
   - Click **Create a Space**
   - Choose datacenter region (e.g., `NYC3`, `SFO3`)
   - **Bucket name**: `nfl-odds-feed` (or your preferred name)
   - **File listing**: Enable (makes your feed publicly browsable)
   - **CDN**: Enable for faster global access
   - Click **Create a Space**

3. **Generate API Keys**
   - Go to **API** > **Spaces Keys**
   - Click **Generate New Key**
   - **Name**: `nfl-odds-fetcher`
   - **Permissions**: Full access
   - **Save the Access Key ID and Secret Key** (you'll need these later)

---

## 🖥️ Step 2: Create DigitalOcean Droplet

1. **Create Droplet**
   - Navigate to **Droplets** > **Create Droplet**
   - **Image**: Ubuntu 22.04 LTS
   - **Plan**: Basic ($6/month plan is sufficient)
   - **CPU**: Regular with SSD (1 vCPU, 1 GB RAM)
   - **Datacenter**: Same region as your Spaces bucket
   - **Authentication**: SSH key (recommended) or password
   - **Hostname**: `nfl-odds-fetcher`
   - Click **Create Droplet**

2. **Get Droplet IP**
   - Note the public IP address (e.g., `159.89.123.456`)

---

## 🚀 Step 3: Deploy Your Code

### Connect to Your Droplet

```bash
# SSH into your droplet (replace with your IP)
ssh root@159.89.123.456
```

### Install Dependencies

```bash
# Update system
apt update && apt upgrade -y

# Install Python and Git
apt install -y python3 python3-pip python3-venv git

# Install other utilities
apt install -y curl htop nano
```

### Clone and Setup Your Repository

```bash
# Clone your repository
git clone https://github.com/djstrauss08/nfl_odds.git
cd nfl_odds

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configure Environment

```bash
# Create .env file with your credentials
nano .env
```

Add your credentials:
```bash
# Your sports betting API key
ODDS_API_KEY=your_api_key_here

# DigitalOcean Spaces credentials
SPACES_ACCESS_KEY=your_spaces_access_key
SPACES_SECRET_KEY=your_spaces_secret_key
```

### Update Configuration

```bash
# Edit config.json to enable Spaces
nano config.json
```

Update the spaces section:
```json
{
  "spaces": {
    "enabled": true,
    "bucket_name": "nfl-odds-feed",
    "region": "nyc3",
    "endpoint_url": "https://nyc3.digitaloceanspaces.com",
    "cache_control": "max-age=3600"
  }
}
```

### Test the Setup

```bash
# Test the fetcher
source venv/bin/activate && python3 nfl_odds_fetcher.py

# Check if files were uploaded to Spaces
# Your feed should be available at:
# https://nfl-odds-feed.nyc3.digitaloceanspaces.com/nfl_odds.json
```

---

## ⏰ Step 4: Setup Hourly Automation

### Install Cron Job

```bash
# Run the automated cron installer
./install_cron.sh
```

Choose option **4** for hourly updates.

### Manual Cron Setup (Alternative)

```bash
# Edit crontab
crontab -e

# Add this line for hourly updates at minute 0
0 * * * * cd /root/nfl_odds && ./run_fetcher.sh >> cron.log 2>&1
```

### Verify Cron Job

```bash
# Check installed cron jobs
crontab -l

# Monitor execution
tail -f cron.log
```

---

## 🌐 Step 5: Access Your Live Feed

Your NFL odds feed will be publicly available at:

```
Main feed:     https://your-bucket-name.region.digitaloceanspaces.com/nfl_odds.json
Minified:      https://your-bucket-name.region.digitaloceanspaces.com/nfl_odds.min.json
```

Example:
```
https://nfl-odds-feed.nyc3.digitaloceanspaces.com/nfl_odds.json
```

---

## 📊 Step 6: Monitoring and Maintenance

### Check System Status

```bash
# SSH into your droplet
ssh root@your-droplet-ip

# Check fetcher status
cd nfl_odds && python3 status.py

# View recent logs
tail -f nfl_odds_fetcher.log

# View cron execution logs
tail -f cron.log
```

### Update Your Code

```bash
# Pull latest changes from GitHub
git pull origin main

# Restart if needed (cron will pick up changes automatically)
```

---

## 💰 Estimated Monthly Costs

- **Droplet**: $6/month (Basic plan)
- **Spaces**: $5/month (250 GB storage + 1 TB transfer)
- **Total**: ~$11/month for automated NFL odds feed

---

## 🔧 Troubleshooting

### Common Issues

1. **API Key Issues**
   ```bash
   # Check environment variables
   echo $ODDS_API_KEY
   
   # Verify .env file
   cat .env
   ```

2. **Spaces Upload Fails**
   ```bash
   # Test Spaces connectivity
   python3 -c "import boto3; print('Boto3 working')"
   
   # Check Spaces credentials
   python3 -c "from nfl_odds_fetcher import NFLOddsFetcher; f = NFLOddsFetcher(); print('Config loaded')"
   ```

3. **Cron Not Running**
   ```bash
   # Check cron service
   systemctl status cron
   
   # Restart cron
   systemctl restart cron
   
   # Check system logs
   journalctl -u cron
   ```

### Performance Optimization

```bash
# Add swap space for small droplet
fallocate -l 1G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
```

---

## 🎉 Success!

Your NFL odds feed is now:
- ✅ Updating automatically every hour
- ✅ Hosted on DigitalOcean Spaces  
- ✅ Publicly accessible via CDN
- ✅ Monitoring with logs
- ✅ Scalable and reliable

Your live feed URL:
`https://your-bucket-name.region.digitaloceanspaces.com/nfl_odds.json`