# Git-Based Vault Sync - Quick Setup

**Automatic synchronization between local machine and cloud VM**

---

## Overview

| Machine | Role | Frequency |
|---------|------|----------|
| **Local** | Push changes | Manual (when you make changes) |
| **Cloud VM** | Pull changes | Automatic (every 2 minutes via cron) |

---

## 1. Enhanced .gitignore ✅

Already created! Protects:
- `.env` and credentials
- Log files
- Dynamic task files (Inbox, Needs_Action, Errors, Done)
- PM2 logs
- Session files
- Tracking databases

**Syncs safely:**
- Personal system files (profile.json, tone.md, behavior.md)
- Accounting files
- Reports
- All scripts and code

---

## 2. sync.sh Script ✅

Safe pull script with conflict prevention.

### Commands

```bash
./sync.sh              # Safe sync (pull from GitHub)
./sync.sh --stash      # Stash local changes, sync, reapply
./sync.sh --discard    # Discard local changes, sync
./sync.sh --resolve    # Manual conflict resolution
./sync.sh --check      # Check sync status
```

---

## 3. Cron Job Setup (Cloud VM)

### Add to crontab

```bash
# Edit crontab
crontab -e

# Add this line (syncs every 2 minutes):
*/2 * * * * cd /home/ubuntu/AI_Employee && ./sync.sh >> logs/sync.log 2>&1
```

### Verify cron is running

```bash
# List cron jobs
crontab -l

# View sync log
tail -f logs/sync.log
```

---

## Local Machine Workflow

### After making changes:

```bash
# 1. Commit your changes
git add .
git commit -m "Updated personal profile"

# 2. Push to GitHub
git push origin main
```

### Before making changes:

```bash
# 1. Pull latest changes
./sync.sh

# 2. Then make your changes
```

---

## Cloud VM Workflow

**Automatic!** Cron handles everything.

To manually sync:
```bash
./sync.sh
```

To check status:
```bash
./sync.sh --check
```

---

## Conflict Prevention

### ✅ DO

- Commit before pulling
- Sync regularly
- Edit different files on different machines

### ❌ DON'T

- Edit same files on both machines
- Ignore conflict warnings
- Force sync unless necessary

---

## Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Sync fails | `./sync.sh --stash` |
| Conflicts | `./sync.sh --resolve` |
| Want to restart | `./sync.sh --discard` |
| Check status | `./sync.sh --check` |

---

## File Summary

| File | Purpose |
|------|---------|
| `.gitignore` | Protects sensitive files from sync |
| `sync.sh` | Safe pull script |
| `SYNC_CONFLICT_GUIDE.md` | Full conflict resolution guide |

---

## Testing the Setup

### Test on Local Machine

```bash
# 1. Make a test change
echo "# Test" >> AI_Employee_Vault/Personal/tone.md

# 2. Commit and push
git add AI_Employee_Vault/Personal/tone.md
git commit -m "Test sync"
git push origin main

# 3. On cloud VM, wait 2 minutes or run: ./sync.sh
# 4. Verify change appeared
cat AI_Employee_Vault/Personal/tone.md
```

### Test on Cloud VM

```bash
# 1. Make a test change on VM
echo "# Test VM" >> AI_Employee_Vault/Personal/tone.md

# 2. Commit and push
git add AI_Employee_Vault/Personal/tone.md
git commit -m "Test sync from VM"
git push origin main

# 3. On local machine, run: ./sync.sh
# 4. Verify change appeared
cat AI_Employee_Vault/Personal/tone.md
```

---

## Lock File

A `.sync.lock` file prevents concurrent syncs:
- Auto-removed after successful sync
- Auto-removed after 5 minutes (stale lock)
- If sync appears stuck: `rm .sync.lock`

---

## Log File

All sync operations logged to: `logs/sync.log`

View recent activity:
```bash
tail -n 20 logs/sync.log
```

---

## Security Checklist ✅

These files are NEVER synced:
- ✅ `.env` (all credentials)
- ✅ `*.log` (log files)
- ✅ `*.session` (session files)
- ✅ `*.token` (API tokens)
- ✅ `*_credentials.json` (credentials)
- ✅ `*_secrets.json` (secrets)
- ✅ `logs/processed_*.json` (tracking databases)
- ✅ Dynamic task files (Inbox, Needs_Action, etc.)

These files ARE synced:
- ✅ Personal system (profile.json, tone.md, behavior.md)
- ✅ Accounting files
- ✅ Reports
- ✅ All scripts and code
- ✅ Documentation
