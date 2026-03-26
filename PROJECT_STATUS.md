# AI Employee - Complete Project Status & Setup Guide

**Last Updated:** 2026-03-17

---

## Project Tier Status

### ✅ Bronze Tier - COMPLETE
| Requirement | Status | File |
|-------------|--------|------|
| Obsidian vault | ✅ | `AI_Employee_Vault/` |
| Dashboard.md | ✅ | `Dashboard.md` |
| Company_Handbook.md | ✅ | `Company_Handbook.md` |
| File system watcher | ✅ | `scripts/watch_inbox.py` |
| Claude Code skills | ✅ | `.claude/skills/*` |
| Basic folder structure | ✅ | Inbox, Needs_Action, Done, Errors, Logs |

### 🟡 Silver Tier - 70% Complete
| Requirement | Status | File | Action Needed |
|-------------|--------|------|---------------|
| Two+ Watcher scripts | ✅ | `watch_inbox.py`, `watch_gmail.py` | Test Gmail watcher |
| Auto-post LinkedIn | ⚠️ | `scripts/post_linkedin.py` | Test & verify |
| Plan.md creation | ✅ | `scripts/task_planner.py` | Integrate |
| MCP server working | ✅ | `mcp-servers/*` | Test connection |
| Human approval | ✅ | `.claude/skills/human-approval/` | Working |
| Scheduling (cron/Task Scheduler) | ❌ | - | **NOT SET UP** |

### ❌ Gold Tier - Not Started
Cross-domain integration, Odoo accounting, autonomous chaining

---

## What's Remaining

### 1. Fix Environment Variable Loading (URGENT)

**Problem:** Scripts don't load `.env` file automatically

**Solution:** Add this to the TOP of every script that needs env vars:

```python
import os
from pathlib import Path

# Load .env file
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()
```

**Files that need this:**
- [ ] `scripts/watch_gmail.py` (already added, test it)
- [ ] `scripts/watch_inbox.py`
- [ ] `scripts/run_ai_employee.py`
- [ ] `scripts/send_email.py`
- [ ] `scripts/post_linkedin.py`
- [ ] `scripts/generate_linkedin_post.py`

### 2. Set Up Windows Task Scheduler (CRITICAL)

**Current Status:** Manual execution only

**Steps:**
1. Open Task Scheduler (`Win + R` → `taskschd.msc`)
2. Create Basic Task named "AI Employee"
3. Trigger: Daily, repeat every 5 minutes indefinitely
4. Action: Start program
   - Program: `python`
   - Arguments: `scripts\run_ai_employee.py --once`
   - Start in: `C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier`
5. Properties: Run whether user is logged in or not

### 3. Integrate Gmail Watcher into Main Loop

**Edit:** `scripts/run_ai_employee.py`

Add to main processing loop:
```python
def main():
    # ... existing code ...

    while True:
        # Process vault inbox
        process_vault_inbox()

        # Process Gmail (NEW)
        subprocess.run([sys.executable, "scripts/watch_gmail.py", "--once"])

        # Sleep
        time.sleep(SCAN_INTERVAL)
```

### 4. Test LinkedIn Auto-Posting

**Status:** Script exists but untested

**Test:**
```bash
# Test LinkedIn connection
python scripts/post_linkedin.py --test
```

**Verify:**
- [ ] LinkedIn credentials in `.env`
- [ ] Playwright browser installed
- [ ] Can successfully post

### 5. Set Up MCP Server Integration

**Status:** MCP servers exist but need connection testing

**Test:**
```bash
# Test individual MCP servers
python mcp-servers/email-mcp/server.py
python mcp-servers/social-mcp/server.py
python mcp-servers/vault-mcp/server.py
```

### 6. Create Master Startup Script

**Create:** `start_ai_employee.bat` (Windows) or `start_ai_employee.sh` (Linux)

```batch
@echo off
echo Starting AI Employee...
cd /d "C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier"

REM Load environment variables
for /f "tokens=*" %%a in (.env) do set %%a

REM Start main scheduler
python scripts\run_ai_employee.py --daemon
```

---

## Complete Setup Checklist

### Step 1: Environment Setup (5 min)
- [ ] Verify `.env` file exists and has all credentials
- [ ] Add env loading code to all scripts
- [ ] Test: `echo %EMAIL_ADDRESS%` shows your email

### Step 2: Gmail Watcher Setup (10 min)
- [ ] Generate Gmail App Password (https://myaccount.google.com/apppasswords)
- [ ] Add to `.env`: `EMAIL_ADDRESS` and `EMAIL_PASSWORD`
- [ ] Test: `python scripts/watch_gmail.py --test`
- [ ] Verify: `python scripts/watch_gmail.py --once` creates tasks

### Step 3: LinkedIn Setup (15 min)
- [ ] Install Playwright: `pip install playwright && playwright install chromium`
- [ ] Add LinkedIn credentials to `.env`
- [ ] Test: `python scripts/post_linkedin.py --test`
- [ ] Verify: Can successfully post to LinkedIn

### Step 4: Scheduler Setup (10 min)
- [ ] Open Task Scheduler
- [ ] Create task to run `scripts\run_ai_employee.py --once` every 5 minutes
- [ ] Set to run whether user is logged in or not
- [ ] Test: Trigger task manually

### Step 5: Integration (10 min)
- [ ] Edit `run_ai_employee.py` to call Gmail watcher
- [ ] Test full pipeline: email → task → plan → done
- [ ] Verify all components work together

### Step 6: Testing (15 min)
- [ ] Send test email to yourself
- [ ] Verify email becomes task in Inbox
- [ ] Verify task becomes plan in Needs_Action
- [ ] Verify plan is executed
- [ ] Verify completed task moves to Done

---

## File Locations Reference

```
bronze-tier/
├── .env                              # All credentials (NEVER COMMIT)
├── .claude/
│   └── skills/                       # AI Employee skills
│       ├── gmail-watcher/           # NEW: Gmail watching
│       ├── vault-watcher/           # File system watching
│       ├── linkedin-post/           # LinkedIn posting
│       ├── gmail-send/              # Email sending
│       └── human-approval/          # Approval workflow
├── scripts/
│   ├── run_ai_employee.py           # MAIN: Orchestrator (needs Gmail integration)
│   ├── watch_gmail.py               # NEW: Gmail IMAP watcher
│   ├── watch_inbox.py               # Vault file watcher
│   ├── task_planner.py              # Creates Plan.md files
│   ├── send_email.py                # Sends emails via SMTP
│   ├── post_linkedin.py             # Posts to LinkedIn
│   └── generate_linkedin_post.py    # Generates LinkedIn content
├── mcp-servers/                      # External action servers
│   ├── email-mcp/
│   ├── social-mcp/
│   └── vault-mcp/
├── AI_Employee_Vault/               # Main workspace
│   ├── Inbox/                       # New tasks arrive here
│   ├── Needs_Action/                # Plans created here
│   ├── Needs_Approval/              # Awaiting human approval
│   ├── Done/                        # Completed tasks
│   ├── Errors/                      # Failed tasks
│   └── Logs/                        # Activity logs
└── logs/                            # System logs
    ├── processed_emails.json        # Gmail email tracker
    └── processed_tasks.json         # Task tracker
```

---

## Daily Usage Commands

```bash
# Check status of everything
python scripts/run_ai_employee.py --status
python scripts/watch_gmail.py --status

# Test individual components
python scripts/watch_gmail.py --once    # Check Gmail once
python scripts/watch_inbox.py --once    # Check vault once
python scripts/send_email.py --test     # Test email sending
python scripts/post_linkedin.py --test  # Test LinkedIn posting

# Run everything manually
python scripts/run_ai_employee.py --once

# Run continuously (for testing)
python scripts/run_ai_employee.py --daemon
```

---

## Troubleshooting

### Issue: "EMAIL_ADDRESS not set"
**Fix:** Add env loading code to script (see Step 1 above)

### Issue: "IMAP login failed"
**Fix:**
1. Enable 2FA on Google account
2. Generate App Password
3. Use App Password (not regular password)

### Issue: "LinkedIn posting fails"
**Fix:**
1. Install Playwright browsers: `playwright install chromium`
2. Check credentials in `.env`
3. Run with `--test` flag for diagnostics

### Issue: "Tasks not being processed"
**Fix:**
1. Check Task Scheduler is running
2. Check logs: `type logs\ai_employee.log`
3. Test manually: `python scripts/run_ai_employee.py --once`

---

## Next Priority Actions

1. **RIGHT NOW:** Fix env loading in `run_ai_employee.py`
2. **NEXT:** Test Gmail watcher with your Gmail account
3. **THEN:** Set up Windows Task Scheduler
4. **FINALLY:** Test complete pipeline end-to-end

---

## Silver Tier Completion Estimate

- **Time Remaining:** 1-2 hours
- **Critical Items:** Env loading, Task Scheduler, Integration testing
- **Nice to Have:** LinkedIn auto-posting (can be done later)

---

## Quick Start Command

After setup, run this to test everything:

```bash
# On Windows
cd C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier
python scripts\watch_gmail.py --once
python scripts\run_ai_employee.py --once
```

Expected result:
- Gmail watcher scans for new emails
- Any new emails become tasks in Inbox
- AI Employee processes tasks into plans
- Plans are executed or marked for approval
