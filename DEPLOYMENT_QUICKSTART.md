# Quick Deploy to Ubuntu - Cheat Sheet

**Copy-paste these commands to deploy AI Employee to Ubuntu VM**

---

## 1. Initial Setup (One-time)

```bash
# Update and install dependencies
sudo apt-get update && sudo apt-get install -y python3 python3-pip python3-venv git nginx

# Install Node.js & PM2
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs
npm install -g pm2
sudo ln -sf ~/.local/bin/pm2 /usr/bin/pm2

# Clone repository
cd ~
git clone https://github.com/DUAAPIRZADA22/HACKATHON-0.git AI_Employee
cd AI_Employee

# Create virtual environment
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip

# Install Python dependencies
pip install -r requirements.txt

# Or if missing:
pip install watchdog requests mcp playwright

# Configure environment
cp .env.example .env
nano .env  # Add your credentials

# Make scripts executable
chmod +x *.sh scripts/*.py

# Run setup
./start.sh setup
```

---

## 2. Start AI Employee

```bash
# Start all processes
./start.sh start

# Configure auto-start on boot
pm2 startup
# Run the command shown
pm2 save
```

---

## 3. Verify Deployment

```bash
# Health check
./health.sh

# View status
./start.sh status

# View logs
./start.sh logs
```

---

## Daily Commands

```bash
./start.sh status    # Check status
./start.sh logs      # View logs
./start.sh restart   # Restart all
./health.sh          # Health check
```

---

## Update Code

```bash
./start.sh update
```

---

## File Structure

```
/home/ubuntu/AI_Employee/
├── ecosystem.config.js    # PM2 config
├── start.sh               # Start all
├── stop.sh                # Stop all
├── health.sh              # Health check
├── .env                   # Credentials
├── venv/                  # Python env
└── scripts/               # All scripts
```

---

## PM2 Commands

```bash
pm2 list                  # List processes
pm2 logs                  # View logs
pm2 restart all           # Restart all
pm2 monit                 # Monitor
pm2 web                   # Web monitor
```

---

## Troubleshooting

```bash
# Check what's wrong
pm2 logs --err

# Restart specific process
pm2 restart ai-employee-orchestrator

# Flush logs
pm2 flush

# Restart PM2 daemon
pm2 update
```
