# PLATINUM TIER - Linux 24/7 Deployment Guide

**Deploy AI Employee to run 24/7 on Ubuntu Linux with PM2 process manager**

---

## Prerequisites

- Ubuntu 20.04+ or Debian-based Linux VM
- At least 1GB RAM, 1 CPU core
- 10GB disk space
- Root or sudo access

---

## Step-by-Step Deployment

### Step 1: Update System & Install Dependencies

```bash
# Update package lists
sudo apt-get update

# Install Python 3, pip, and Node.js
sudo apt-get install -y python3 python3-pip python3-venv git nginx

# Install Node.js (for PM2)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Verify installations
python3 --version
node --version
npm --version
```

---

### Step 2: Clone Repository

```bash
# Navigate to home directory
cd ~

# Clone your repository
git clone https://github.com/DUAAPIRZADA22/HACKATHON-0.git AI_Employee

# Enter project directory
cd AI_Employee
```

---

### Step 3: Create Virtual Environment

```bash
# Create Python virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip
```

---

### Step 4: Install Python Dependencies

```bash
# Install from requirements.txt
pip install -r requirements.txt

# If requirements.txt is missing, install core packages:
pip install watchdog requests mcp playwright pytest
```

---

### Step 5: Install PM2 Process Manager

```bash
# Install PM2 globally
npm install -g pm2

# Create PM2 symlink
sudo ln -sf ~/.local/bin/pm2 /usr/bin/pm2

# Verify PM2 installation
pm2 --version
```

---

### Step 6: Configure Environment Variables

```bash
# Copy environment template
cp .env.example .env

# Edit with your credentials
nano .env
```

**Add your credentials:**
```bash
# Email
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password

# LinkedIn
LINKEDIN_EMAIL=your_email@gmail.com
LINKEDIN_PASSWORD=your_password

# Twitter (optional)
TWITTER_BEARER_TOKEN=your_token

# Odoo (optional)
ODOO_URL=http://localhost:8069
ODOO_DB=odoo
ODOO_USERNAME=admin
ODOO_PASSWORD=admin

# Facebook (optional)
FACEBOOK_APP_ID=your_app_id
FACEBOOK_APP_SECRET=your_app_secret
FACEBOOK_ACCESS_TOKEN=your_token
FACEBOOK_PAGE_ID=your_page_id
```

---

### Step 7: Create Required Directories

```bash
# Create all vault directories
mkdir -p AI_Employee_Vault/{Inbox,Needs_Action,Needs_Approval,Done,Errors,Accounting,Reports,Logs,Accounts,Audit}
mkdir -p AI_Employee_Vault_Business/{Inbox,Needs_Action,Done,Errors,Accounting,Reports,Logs}
mkdir -p AI_Employee_Vault_Personal/{Inbox,Needs_Action,Done,Errors,Logs}
mkdir -p logs
```

---

### Step 8: Make Scripts Executable

```bash
# Make all shell scripts executable
chmod +x *.sh

# Make Python scripts executable
chmod +x scripts/*.py

# Verify permissions
ls -la *.sh
```

---

### Step 9: Initial Setup

```bash
# Run initial setup
./start.sh setup
```

This will:
- Check Python installation
- Create virtual environment
- Install dependencies
- Install PM2
- Check .env file
- Create directories
- Set permissions

---

### Step 10: Start AI Employee

```bash
# Start all processes with PM2
./start.sh start
```

Or manually:
```bash
pm2 start ecosystem.config.js
```

---

### Step 11: Configure PM2 Startup on Boot

```bash
# Generate startup script
pm2 startup

# Copy and run the command shown, e.g.:
# sudo env PATH=$PATH:/usr/bin pm2 startup systemd -u ubuntu --hp /home/ubuntu
```

---

### Step 12: Save PM2 Configuration

```bash
# Save current process list
pm2 save
```

---

## Health Check

Verify everything is running:

```bash
# Run health check
./health.sh

# Or check PM2 status
pm2 list

# View live logs
pm2 logs

# Check specific process
pm2 show ai-employee-orchestrator
```

---

## Management Commands

### View Status
```bash
./start.sh status
# or
pm2 list
```

### View Logs
```bash
./start.sh logs
# or
pm2 logs
```

### Restart All
```bash
./start.sh restart
# or
pm2 restart all
```

### Stop All
```bash
./start.sh stop
# or
pm2 stop all
```

### Restart Single Process
```bash
pm2 restart ai-employee-orchestrator
pm2 restart gmail-watcher
pm2 restart ralph-wiggum-loop
```

### Flush Logs
```bash
pm2 flush
```

---

## Monitor with PM2 Plus (Optional)

```bash
# Link to PM2 Plus monitoring
pm2 link <secret_key> <public_key>

# Or use PM2.io
pm2 web
```

---

## Update Deployments

When you push new code to GitHub:

```bash
# Update script
./start.sh update
```

Or manually:
```bash
# Stop processes
pm2 stop all

# Pull latest changes
git pull origin main

# Update dependencies
source venv/bin/activate
pip install -r requirements.txt

# Restart
pm2 restart all
```

---

## Troubleshooting

### Processes not starting?

```bash
# Check PM2 logs
pm2 logs --err

# Check system logs
journalctl -u pm2-root -n 50

# Restart PM2 daemon
pm2 update
```

### Out of memory?

```bash
# Check memory usage
pm2 monit

# Increase max memory in ecosystem.config.js
# Edit max_memory_restart: '500M' to '1G'

# Restart
pm2 restart all
```

### Permissions issues?

```bash
# Fix script permissions
chmod +x *.sh
chmod +x scripts/*.py

# Fix directory permissions
chmod -R 755 AI_Employee_Vault/
chmod -R 755 logs/
```

### Gmail authentication failing?

```bash
# Generate new app password
# Go to: https://myaccount.google.com/apppasswords
# Update .env with new password
nano .env

# Restart gmail-watcher
pm2 restart gmail-watcher
```

---

## Firewall Configuration

If using a cloud VM, open necessary ports:

```bash
# Configure UFW firewall
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP (optional dashboard)
sudo ufw allow 443/tcp   # HTTPS (optional)
sudo ufw enable
```

---

## Reverse Proxy with Nginx (Optional)

For web dashboard access:

```bash
# Create nginx config
sudo nano /etc/nginx/sites-available/ai-employee
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/ai-employee /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## Quick Reference

| Command | Description |
|---------|-------------|
| `./start.sh start` | Start all processes |
| `./start.sh stop` | Stop all processes |
| `./start.sh restart` | Restart all processes |
| `./start.sh status` | Show process status |
| `./start.sh logs` | Show live logs |
| `./start.sh health` | Run health check |
| `./health.sh` | Detailed health check |
| `./stop.sh` | Stop all processes |
| `pm2 list` | List all processes |
| `pm2 logs` | View logs |
| `pm2 monit` | Real-time monitoring |
| `pm2 web` | Web-based monitor |

---

## File Locations After Deployment

```
/home/ubuntu/AI_Employee/
├── ecosystem.config.js    # PM2 configuration
├── start.sh               # Start script
├── stop.sh                # Stop script
├── health.sh              # Health check script
├── .env                   # Environment variables
├── venv/                  # Python virtual environment
├── scripts/               # Python scripts
├── AI_Employee_Vault/     # Main vault
├── AI_Employee_Vault_Business/
├── AI_Employee_Vault_Personal/
└── logs/                  # Log files
```

---

## PM2 Ecosystem Processes

| Process | Script | Purpose |
|---------|--------|---------|
| ai-employee-orchestrator | run_ai_employee.py --daemon | Main orchestrator |
| gmail-watcher | watch_gmail.py --daemon | Gmail monitoring |
| file-watcher | watch_inbox.py --daemon | Vault inbox monitoring |
| ralph-wiggum-loop | ralph_wiggum_loop.py --daemon | Autonomous chaining |
| log-watcher | log_watcher.py --daemon | Log monitoring |
| scheduler-integration | scheduler_integration.py --daemon | Background scheduler |

---

## Support

For issues or questions:
- GitHub: https://github.com/DUAAPIRZADA22/HACKATHON-0
- Check logs: `./start.sh logs`
- Run health check: `./health.sh`

---

## Platinum Tier Features Delivered ✅

- ✅ Python virtual environment setup
- ✅ All dependencies installed
- ✅ PM2 process manager configured
- ✅ 6 processes running 24/7
- ✅ Auto-restart on crash
- ✅ Auto-start on system reboot
- ✅ Health monitoring
- ✅ Log management
- ✅ Easy deployment scripts
- ✅ Production-ready configuration
