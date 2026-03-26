# PLATINUM TIER - COMPLETION GUIDE

**Complete the remaining 30% to achieve Platinum status**

---

## SUMMARY OF WHAT'S LEFT

| Component | Status | Time to Complete |
|-----------|--------|------------------|
| WhatsApp Integration | 🟡 Partial | 1-2 hours |
| Base Watcher Template | ✅ Done | - |
| File System Watcher | ✅ Done | - |
| Retry Logic | ✅ Done | - |
| Test Cloud/Local Handoff | ❌ Not Done | 2 hours |
| Security Features (DRY_RUN) | ❌ Not Done | 1 hour |
| Audit Logging Format | ❌ Not Done | 1 hour |
| Deploy Odoo Instance | ❌ Not Done | 2-3 hours |
| End-to-End Demo | ❌ Not Done | 2 hours |

**Total Remaining:** ~10-12 hours of work

---

## STEP 1: Complete WhatsApp Setup (1-2 hours)

### 1.1 Install Dependencies
```bash
pip install playwright watchdog
playwright install chromium
```

### 1.2 Add to `.env` file
```bash
# WhatsApp Business API (for production)
WHATSAPP_PHONE_NUMBER_ID=your_phone_id_here
WHATSAPP_ACCESS_TOKEN=your_access_token_here

# WhatsApp Web Session (for watcher - requires manual login first)
WHATSAPP_SESSION_PATH=/path/to/whatsapp_session
```

### 1.3 Setup WhatsApp Web Session (One-time)
```bash
# 1. Open browser and go to https://web.whatsapp.com
# 2. Scan QR code with your phone
# 3. Close browser
# 4. Set WHATSAPP_SESSION_PATH to your browser profile
```

### 1.4 Test WhatsApp Integration
```bash
# Test WhatsApp skill
python .claude/skills/whatsapp-send/scripts/whatsapp_send.py --status

# Test WhatsApp watcher (one-time)
python scripts/whatsapp_watcher.py --once
```

---

## STEP 2: Add Security Features (1 hour)

### 2.1 Add DRY_RUN Mode to Scripts

Add this to the top of each action script:

```python
# Add to: send_email.py, post_linkedin.py, whatsapp_send.py

import os

# Check DRY_RUN mode
DRY_RUN = os.environ.get("DRY_RUN", "false").lower() == "true"

# In your send function:
def send_email(to, subject, body):
    if DRY_RUN:
        logger.info(f"[DRY RUN] Would send email to {to}")
        logger.info(f"  Subject: {subject}")
        logger.info(f"  Body: {body[:50]}...")
        return {"success": True, "dry_run": True}
    # Actual send logic here...
```

### 2.2 Update `.env` file
```bash
# Security Settings
DRY_RUN=false                    # Set to 'true' for testing
RATE_LIMIT_EMAIL=10              # Max emails per hour
RATE_LIMIT_PAYMENT=3             # Max payments per hour
RATE_LIMIT_POST=5                # Max social posts per hour
```

---

## STEP 3: Fix Audit Logging Format (1 hour)

### 3.1 Update Audit Logger

Edit `scripts/audit_logger.py` to use required JSON format:

```python
import json
from datetime import datetime
from pathlib import Path

AUDIT_DIR = VAULT_ROOT / "Logs" / "Audit"
AUDIT_DIR.mkdir(parents=True, exist_ok=True)

def log_action(action_type, target, parameters, approval_status, approved_by, result):
    """Log action in required JSON format."""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "action_type": action_type,
        "actor": "claude_code",
        "target": target,
        "parameters": parameters,
        "approval_status": approval_status,
        "approved_by": approved_by,
        "result": result
    }

    # Write to dated log file
    log_file = AUDIT_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.json"
    with open(log_file, 'a') as f:
        f.write(json.dumps(log_entry) + '\n')

    # Also rotate old logs (> 90 days)
    rotate_logs()

def rotate_logs():
    """Remove logs older than 90 days."""
    from datetime import timedelta
    cutoff = datetime.now() - timedelta(days=90)

    for log_file in AUDIT_DIR.glob("*.json"):
        if datetime.fromtimestamp(log_file.stat().st_mtime) < cutoff:
            log_file.unlink()
```

---

## STEP 4: Test Cloud/Local Handoff (2 hours)

### 4.1 Create Test Scenario

Create a test email file in `Needs_Action/email/`:

```markdown
# test_email_handoff.md
---
type: email
from: test@example.com
subject: Platinum Tier Test Email
received: 2026-03-26T10:00:00Z
priority: high
status: pending
---

## Email Content

This is a test email for Platinum Tier Cloud/Local handoff verification.

## Expected Flow
1. Cloud Processor should draft a reply
2. Move to Pending_Approval/email/
3. Local Processor should send after approval
4. Move to Done/
```

### 4.2 Run Cloud Processor
```bash
# On Cloud VM (or simulate locally)
python scripts/cloud_processor.py --scan

# Check Pending_Approval folder
ls AI_Employee_Vault/Pending_Approval/email/
```

### 4.3 Approve and Run Local Processor
```bash
# Move to Approved
mv AI_Employee_Vault/Pending_Approval/email/* AI_Employee_Vault/Approved/

# Run Local Processor
python scripts/local_processor.py --scan

# Verify it's in Done
ls AI_Employee_Vault/Done/
```

---

## STEP 5: Update PM2 Ecosystem (30 minutes)

### 5.1 Add New Processes to `ecosystem.config.js`

```javascript
module.exports = {
  apps: [
    // ... existing processes ...

    // Add WhatsApp Watcher
    {
      name: "whatsapp-watcher",
      script: "scripts/whatsapp_watcher.py",
      interpreter: "python3",
      args: "--daemon --interval 60",
      cwd: "/home/ubuntu/AI_Employee",
      error_file: "logs/whatsapp-watcher-error.log",
      out_file: "logs/whatsapp-watcher-out.log",
      max_restarts: 10,
      max_memory_restart: "500M"
    },

    // Add File System Watcher
    {
      name: "filesystem-watcher",
      script: "scripts/filesystem_watcher.py",
      interpreter: "python3",
      args: "--daemon --watch /home/ubuntu/AI_Employee/Drop_Folder",
      cwd: "/home/ubuntu/AI_Employee",
      error_file: "logs/filesystem-watcher-error.log",
      out_file: "logs/filesystem-watcher-out.log",
      max_restarts: 10
    }
  ]
};
```

### 5.2 Restart PM2
```bash
pm2 restart all
pm2 save
```

---

## STEP 6: Deploy Odoo (2-3 hours) - OPTIONAL

### Option A: Docker (Recommended - 30 minutes)
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Run Odoo container
docker run -d \
  -e POSTGRES_USER=odoo \
  -e POSTGRES_PASSWORD=odoo \
  -e POSTGRES_DB=postgres \
  --name db \
  postgres:15

docker run -d \
  -p 8069:8069 \
  --name odoo \
  --link db:db \
  -e HOST=db \
  -e USER=odoo \
  -e PASSWORD=odoo \
  odoo:16

# Access at: http://localhost:8069
```

### Option B: Manual Installation (2-3 hours)
Follow: `ODOO_INSTALL_GUIDE.md`

### 6.1 Update `.env` for Odoo
```bash
# Odoo Configuration
ODOO_URL=http://localhost:8069
ODOO_DB=odoo
ODOO_USER=admin
ODOO_PASSWORD=admin
```

### 6.2 Test Odoo MCP
```bash
python mcp-servers/odoo-mcp/server.py --test
```

---

## STEP 7: End-to-End Demo (2 hours)

### 7.1 Complete Demo Flow

```bash
# 1. Start all watchers
pm2 start all

# 2. Simulate incoming email
# Create test file in Needs_Action/email/

# 3. Wait for Cloud Processor
# Check Pending_Approval/ for draft

# 4. Approve the draft
mv Pending_Approval/email/* Approved/

# 5. Wait for Local Processor
# Check Done/ for completion

# 6. Verify Dashboard updated
cat Dashboard.md

# 7. Check audit log
ls AI_Employee_Vault/Logs/Audit/
```

### 7.2 Demo Checklist

- [ ] Email arrives → Cloud drafts reply ✅
- [ ] Draft moved to Pending_Approval ✅
- [ ] User approves → Moved to Approved ✅
- [ ] Local executes send ✅
- [ ] Task moved to Done ✅
- [ ] Dashboard updated ✅
- [ ] Audit log entry created ✅
- [ ] No duplicate processing ✅

---

## QUICK COMMANDS

### Installation
```bash
# Install all dependencies
pip install -r requirements.txt
playwright install chromium

# Run full setup
python scripts/install_all.py
```

### Testing
```bash
# Test WhatsApp
python .claude/skills/whatsapp-send/scripts/whatsapp_send.py --status

# Test File Watcher
python scripts/filesystem_watcher.py --once

# Test Cloud/Local flow
python scripts/cloud_processor.py --scan
python scripts/local_processor.py --scan

# Health check
python scripts/watchdog.py --status
```

### Deployment
```bash
# Start everything
pm2 start ecosystem.config.js

# Check status
pm2 status

# View logs
pm2 logs

# Restart
pm2 restart all
```

---

## FILES CREATED (This Session)

| File | Purpose |
|------|---------|
| `.claude/skills/whatsapp-send/SKILL.md` | WhatsApp skill docs |
| `.claude/skills/whatsapp-send/scripts/whatsapp_send.py` | WhatsApp send script |
| `scripts/base_watcher.py` | Base watcher template |
| `scripts/whatsapp_watcher.py` | WhatsApp watcher |
| `scripts/filesystem_watcher.py` | File system watcher |
| `scripts/retry_logic.py` | Retry decorator |
| `AI_Employee_Vault/Business_Goals.md` | Business goals template |

---

## AFTER COMPLETION

Once all steps are done, your system will have:

✅ **Bronze Tier**: File watching, task processing
✅ **Silver Tier**: Gmail, LinkedIn, scheduling
✅ **Gold Tier**: Ralph chaining, CEO briefing, audit logs
✅ **Platinum Tier**: Cloud/Local work zones, 24/7 operation, WhatsApp, retry logic

**Total Features:** 50+ automated capabilities

---

## ESTIMATED COMPLETION TIME

| Session | Tasks | Time |
|---------|-------|------|
| Session 1 | WhatsApp setup, security features | 2-3 hours |
| Session 2 | Audit logging, retry logic testing | 1-2 hours |
| Session 3 | Cloud/Local handoff testing | 2 hours |
| Session 4 | Odoo deployment (optional) | 2-3 hours |
| Session 5 | End-to-end demo, documentation | 2 hours |

**Total: 10-13 hours**

---

## NEED HELP?

Each script has `--help` option:
```bash
python scripts/whatsapp_watcher.py --help
python scripts/cloud_processor.py --help
python scripts/local_processor.py --help
```

Check logs for errors:
```bash
tail -f logs/*.log
```

---

*Good luck completing Platinum Tier! 🚀*
