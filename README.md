# 🤖 Personal AI Employee - Complete Automation Suite

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)]()
[![Tiers](https://img.shields.io/badge/Tiers-4%20Tiers-orange)]()

> **Your complete AI-powered personal automation assistant** - From basic task management to enterprise-grade social media automation and business intelligence.

---

## 🎯 Overview

This project is a comprehensive **AI Employee system** that automates personal and business tasks across multiple platforms. Built with a **tiered architecture** (Bronze → Silver → Gold → Platinum), it scales from simple file monitoring to full enterprise automation with ERP integration.

### ✨ Key Features

- 📧 **Email Automation** - Gmail monitoring, triage, and intelligent responses
- 📱 **Social Media Management** - Twitter/X, LinkedIn, Instagram, Facebook automation
- 💼 **Business Intelligence** - Odoo ERP/CRM integration for invoices and customers
- 📊 **Web Dashboard** - Real-time monitoring and task management
- 🔔 **WhatsApp Integration** - Message watching and urgent task detection
- 🎯 **Task Processing** - Autonomous task chaining and CEO briefings
- 🔒 **Enterprise Security** - Audit logging, rate limiting, DRY_RUN mode

---

## 🏗️ Architecture Tiers

### 🥉 Bronze Tier - Foundation

**Core Task Processing System**

- ✅ File system watcher for real-time task detection
- ✅ Task processing with markdown-based workflow
- ✅ Basic logging and error handling
- ✅ Vault-based task management (Inbox → Done)

**Perfect for:** Basic task automation and file monitoring

### 🥈 Silver Tier - Communication

**Multi-Channel Communication Hub**

- ✅ Gmail integration with IMAP monitoring
- ✅ LinkedIn automated posting
- ✅ Email sending with SMTP
- ✅ Task scheduling system
- ✅ Persistent task state management

**Perfect for:** Social media management and email automation

### 🥇 Gold Tier - Intelligence

**Advanced AI Features**

- ✅ Ralph Chaining - Autonomous task linking
- ✅ CEO Briefing generation - Executive summaries
- ✅ Audit logging - Complete action tracking
- ✅ Error recovery with automatic retry
- ✅ Context-aware task processing

**Perfect for:** Business intelligence and automated reporting

### 💎 Platinum Tier - Enterprise

**Complete Business Automation**

- ✅ Cloud/Local work-zone separation
- ✅ Approval workflow system
- ✅ 24/7 daemon operation
- ✅ DRY_RUN mode for safe testing
- ✅ Rate limiting protection
- ✅ WhatsApp message watching
- ✅ Odoo ERP/CRM integration
- ✅ Web dashboard with real-time monitoring
- ✅ Complete audit trail (JSON format)
- ✅ Cross-platform deployment support

**Perfect for:** Enterprise-grade automation and business operations

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Git
- Google Chrome (for social media automation)

### Installation

```bash
# Clone the repository
git clone https://github.com/DUAAPIRZADA22/Hackathon-0-Personal-AI-Employee.git
cd Hackathon-0-Personal-AI-Employee

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Copy environment template
copy .env.example .env

# Edit .env with your credentials
notepad .env  # Windows
nano .env     # Linux/Mac
```

### Configuration

Create a `.env` file with your credentials:

```bash
# === ESSENTIAL CREDENTIALS ===

# Gmail Configuration
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password

# LinkedIn Configuration
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password

# Twitter/X Configuration
TWITTER_USERNAME=your_username
TWITTER_PASSWORD=your_password
TWITTER_BEARER_TOKEN=your_bearer_token

# Instagram Configuration
INSTAGRAM_USERNAME=your_username
INSTAGRAM_PASSWORD=your_password

# Odoo ERP Configuration
ODOO_HOST=localhost
ODOO_PORT=8069
ODOO_DATABASE=ai_employee
ODOO_USERNAME=admin@example.com
ODOO_PASSWORD=admin

# WhatsApp Configuration
WHATSAPP_SESSION_PATH=./whatsapp_session

# === SECURITY SETTINGS ===
DRY_RUN=true                     # Set to 'false' for production
RATE_LIMIT_EMAIL=10              # Max emails per hour
RATE_LIMIT_POST=5                # Max social posts per hour
RATE_LIMIT_WHATSAPP=20           # Max WhatsApp messages per hour

# === DASHBOARD CONFIGURATION ===
DASHBOARD_USER=admin
DASHBOARD_PASSWORD=admin123
DASHBOARD_PORT=5000
```

---

## 💻 Usage Commands

### System Management

```bash
# Run once (for testing)
python scripts/run_ai_employee.py --once

# Run as daemon (24/7 operation)
python scripts/run_ai_employee.py --daemon

# Check system status
python scripts/run_ai_employee.py --status

# Run complete demo
python scripts/platinum_demo.py --demo full

# Verify tier installation
python scripts/verify_tiers.py
```

### Dashboard

```bash
# Start web dashboard
python dashboard/app.py

# Access at: http://localhost:5000
```

### Social Media Automation

```bash
# Twitter/X posting
python scripts/twitter_automation.py --content "Your tweet here"

# Instagram posting
python scripts/instagram_post.py --image "photo.jpg" --caption "Your caption"

# Instagram story
python scripts/instagram_post.py --image "story.jpg" --story

# LinkedIn posting
python scripts/post_linkedin.py --content "Your post content"

# Meta (Facebook/Instagram) API posting
claude-code social-meta --platform facebook --content "Your post"
```

### Business Operations

```bash
# Test Odoo integration
python scripts/test_odoo.py

# Sync customers from Odoo
python scripts/odoo_integration.py --sync-customers

# Sync invoices from Odoo
python scripts/odoo_integration.py --sync-invoices

# Generate CEO briefing
python scripts/run_ai_employee.py --briefing
```

### Testing & Validation

```bash
# Test all integrations
python scripts/run_tests.py

# Test Twitter connection
python scripts/test_twitter.py

# Test Instagram connection
python scripts/test_instagram.py

# Test LinkedIn connection
python scripts/test_linkedin.py

# Test WhatsApp connection
python scripts/test_whatsapp.py

# Test cloud/local handoff
python scripts/test_cloud_local_handoff.py --full
```

### WhatsApp Integration

```bash
# Setup WhatsApp session (first time only)
python scripts/setup_whatsapp.py

# Run WhatsApp watcher
python scripts/whatsapp_watcher.py --daemon --interval 60

# Run once
python scripts/whatsapp_watcher.py --once
```

### Odoo ERP Operations

```bash
# Start Odoo with Docker
cd odoo-docker
docker-compose up -d

# Check Odoo status
docker-compose ps

# View Odoo logs
docker-compose logs -f

# Stop Odoo
docker-compose down
```

---

## 📂 Project Structure

```
Hackathon-0-Personal-AI-Employee/
├── .claude/
│   └── skills/                    # Claude Code integration
│       ├── AI_Employee_Vault/     # Vault management skill
│       ├── twitter-post/          # Twitter automation skill
│       ├── whatsapp-send/         # WhatsApp sending skill
│       ├── linkedin-post/         # LinkedIn automation skill
│       └── social-meta/           # Meta API integration
├── AI_Employee_Vault/             # Task management vault
│   ├── Inbox/                     # New tasks arrive here
│   ├── Needs_Action/              # Active tasks
│   ├── Pending_Approval/          # Awaiting approval (Platinum)
│   ├── Approved/                  # Approved for execution
│   ├── In_Progress/               # Currently processing
│   ├── Done/                      # Completed tasks
│   ├── Errors/                    # Failed tasks
│   ├── Logs/                      # System logs
│   │   ├── Audit/                 # JSON audit trails
│   │   └── RateLimits/            # Rate limiting state
│   ├── Company_Handbook.md        # Business rules
│   └── Dashboard.md               # Dashboard docs
├── dashboard/                     # Web dashboard
│   ├── app.py                     # Flask application
│   └── templates/                 # HTML templates
├── scripts/                      # Core automation scripts
│   ├── run_ai_employee.py         # Main orchestrator
│   ├── platinum_demo.py           # Demo script
│   ├── verify_tiers.py            # Tier verification
│   ├── run_tests.py               # Test suite
│   ├── twitter_automation.py      # Twitter posting
│   ├── instagram_post.py          # Instagram posting
│   ├── linkedin_automation.py     # LinkedIn automation
│   ├── whatsapp_watcher.py        # WhatsApp monitoring
│   ├── send_email.py              # Email sending
│   ├── odoo_integration.py        # Odoo ERP integration
│   ├── odoo_api.py                # Odoo API client
│   ├── security.py                # Security module
│   └── system_health.py           # Health monitoring
├── odoo-docker/                   # Odoo containerization
│   ├── docker-compose.yml
│   └── config/
│       └── odoo.conf
├── mcp-servers/                   # Model Context Protocol servers
│   └── business-mcp/              # Business intelligence server
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
├── .gitignore                     # Git exclusions
└── README.md                      # This file
```

---

## 🔧 Tier-by-Tier Setup Guide

### 🥉 Bronze Tier Setup

```bash
# 1. Install dependencies
pip install watchdog pyyaml

# 2. Create vault directories
mkdir -p AI_Employee_Vault/{Inbox,Needs_Action,Done,Errors,Logs}

# 3. Run base watcher
python scripts/base_watcher.py

# 4. Create a test task
echo "# Test Task" > AI_Employee_Vault/Inbox/test.md
```

### 🥈 Silver Tier Setup

```bash
# 1. Configure Gmail credentials in .env
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password

# 2. Configure LinkedIn credentials
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password

# 3. Test Gmail integration
python scripts/watch_gmail.py --test

# 4. Test LinkedIn posting
python scripts/post_linkedin.py --test
```

### 🥇 Gold Tier Setup

```bash
# 1. Enable audit logging
mkdir -p AI_Employee_Vault/Logs/Audit

# 2. Configure Ralph chaining
# Add to Company_Handbook.md:
# ralph_chaining: true

# 3. Generate CEO briefing
python scripts/run_ai_employee.py --briefing

# 4. Check audit logs
ls AI_Employee_Vault/Logs/Audit/
```

### 💎 Platinum Tier Setup

```bash
# 1. Configure all credentials in .env
# (see Configuration section above)

# 2. Setup WhatsApp session
python scripts/setup_whatsapp.py

# 3. Start Odoo with Docker
cd odoo-docker
docker-compose up -d

# 4. Start dashboard
python dashboard/app.py

# 5. Run daemon mode
python scripts/run_ai_employee.py --daemon

# 6. Verify all systems
python scripts/verify_tiers.py
```

---

## 🔒 Security Features

### DRY_RUN Mode

Test your automations safely without real actions:

```bash
# Enable in .env
DRY_RUN=true

# All actions will be logged but not executed
# Perfect for testing and development
```

### Rate Limiting

Prevent abuse and protect your accounts:

```bash
# Configure in .env
RATE_LIMIT_EMAIL=10              # Max 10 emails/hour
RATE_LIMIT_POST=5                # Max 5 posts/hour
RATE_LIMIT_WHATSAPP=20           # Max 20 messages/hour
RATE_LIMIT_PAYMENT=3             # Max 3 payments/hour
```

### Audit Logging

Complete audit trail in JSON format:

```json
{
  "timestamp": "2026-04-04T12:00:00Z",
  "action_type": "email",
  "actor": "claude_code",
  "target": "recipient@example.com",
  "parameters": {
    "subject": "Test Email",
    "body": "Test content"
  },
  "approval_status": "approved",
  "approved_by": "claude_code",
  "result": "success",
  "dry_run": false
}
```

---

## 🌐 Web Dashboard

Access your AI Employee dashboard at **http://localhost:5000**

### Dashboard Features

- 📊 **Real-time Status** - Monitor all services
- 📝 **Task Management** - View and manage tasks
- 📈 **Analytics** - Business intelligence insights
- 🔔 **Alerts** - System notifications
- 📋 **Logs** - View system logs
- ⚙️ **Settings** - Configure your AI Employee

### Dashboard Screens

- **Dashboard** - Overview of all systems
- **Inbox** - New tasks
- **Tasks** - Active task management
- **Business** - Odoo integration data
- **Done** - Completed tasks
- **Logs** - System logs and audit trails

---

## 🧪 Testing

### Run All Tests

```bash
python scripts/run_tests.py
```

### Individual Platform Tests

```bash
# Twitter
python scripts/test_twitter.py

# Instagram
python scripts/test_instagram.py

# LinkedIn
python scripts/test_linkedin.py

# WhatsApp
python scripts/test_whatsapp.py

# Odoo
python scripts/test_odoo.py
```

### Integration Tests

```bash
# Cloud/Local handoff test
python scripts/test_cloud_local_handoff.py --full

# System health check
python scripts/system_health.py
```

---

## 🚀 Deployment

### Local Deployment

```bash
# Start all services
python scripts/run_ai_employee.py --daemon

# Start dashboard
python dashboard/app.py

# Start Odoo
cd odoo-docker && docker-compose up -d
```

### Cloud Deployment (Oracle Cloud)

For 24/7 operation, deploy to Oracle Cloud free tier:

```bash
# 1. Create Oracle Cloud VM (Ubuntu 20.04+)
# 2. SSH into your VM
ssh ubuntu@YOUR_ORACLE_IP

# 3. Clone repository
git clone https://github.com/DUAAPIRZADA22/Hackathon-0-Personal-AI-Employee.git
cd Hackathon-0-Personal-AI-Employee

# 4. Run setup
bash setup_on_new_laptop.bat

# 5. Configure .env with your credentials
nano .env

# 6. Start with PM2
pm2 start ecosystem.windows.config.js
pm2 save
pm2 startup
```

---

## 📚 Documentation

### Setup Guides

- [QUICK_START.md](QUICK_START.md) - Quick start guide
- [SETUP_GUIDE.md](SETUP_GUIDE.md) - Detailed setup instructions
- [WHA TSAPP_SETUP_GUIDE.md](WHATSAPP_SETUP_GUIDE.md) - WhatsApp configuration
- [INSTAGRAM_FACEBOOK_SETUP.md](INSTAGRAM_FACEBOOK_SETUP.md) - Social media setup
- [ODOO_INTEGRATION_GUIDE.md](ODOO_INTEGRATION_GUIDE.md) - Odoo ERP integration

### Status Reports

- [STATUS_REPORT.md](STATUS_REPORT.md) - Complete system status
- [PLATINUM_TIER_COMPLETE.md](PLATINUM_TIER_COMPLETE.md) - Platinum tier features

---

## 🛠️ Troubleshooting

### Common Issues

**Problem:** Virtual environment not activating
```bash
# Solution: Use correct activation script
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

**Problem:** Module not found
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt
```

**Problem:** Playwright browsers not installed
```bash
# Solution: Install browsers
playwright install chromium
```

**Problem:** WhatsApp QR code keeps appearing
```bash
# Solution: Create fresh session
python scripts/setup_whatsapp.py
```

**Problem:** Odoo connection refused
```bash
# Solution: Start Odoo container
cd odoo-docker
docker-compose up -d
```

### Debug Mode

Enable debug logging:

```bash
# Set in .env
DEBUG=true
LOG_LEVEL=DEBUG

# View logs
tail -f logs/ai_employee.log
```

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👥 Authors

- **DUAA PIRZADA** - *Initial work* - [DUAAPIRZADA22](https://github.com/DUAAPIRZADA22)

---

## 🙏 Acknowledgments

- Anthropic Claude for AI assistance
- Open-source community for excellent tools
- All contributors and testers

---

## 📞 Support

For support, please open an issue in the GitHub repository or contact duaaapirzada007@gmail.com.

---

## 🎉 Success Metrics

Your AI Employee is fully operational when:

- ✅ All tiers verified (Bronze, Silver, Gold, Platinum)
- ✅ Dashboard accessible at http://localhost:5000
- ✅ All tests passing
- ✅ Odoo integration working
- ✅ Social media accounts connected
- ✅ WhatsApp session active
- ✅ Audit logs being generated
- ✅ Daemon mode running 24/7

---

**Built with ❤️ by DUAA PIRZADA**

*Last Updated: April 2026*

*Version: 1.0.0 - Platinum Tier*
