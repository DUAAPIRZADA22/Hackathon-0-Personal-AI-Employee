# CEO Weekly Briefing - Setup Guide

**Automated weekly executive reporting system**

---

## Overview

The CEO Weekly Briefing system automatically generates comprehensive executive reports every Sunday, covering:

- ✅ Completed tasks (from /Done folder)
- 💰 Financial summary (income/expenses/balance)
- ⏳ Pending approvals
- 🚨 System issues and errors
- 📈 Actionable recommendations

---

## Files Created

| File | Purpose |
|------|---------|
| `scripts/weekly_ceo_briefing.py` | Main briefing generation script |
| `AI_Employee_Vault/Briefings/` | Output folder for weekly reports |
| `AI_Employee_Vault/Briefings/YYYY-MM-DD_CEO_Briefing.md` | Individual briefing files |

---

## Quick Start

### 1. Manual Run (Test)

```bash
# Run the briefing script manually
python scripts/weekly_ceo_briefing.py

# Preview without saving
python scripts/weekly_ceo_briefing.py --preview

# Generate for specific date
python scripts/weekly_ceo_briefing.py --date 2026-03-26
```

### 2. View Generated Briefing

```bash
# List all briefings
ls -la AI_Employee_Vault/Briefings/

# View latest briefing
cat AI_Employee_Vault/Briefings/$(ls -t AI_Employee_Vault/Briefings/ | head -1)
```

---

## Cron Job Setup (Automatic)

### Linux / macOS / Cloud VM

```bash
# Open crontab for editing
crontab -e

# Add this line to run every Sunday at 9:00 AM
0 9 * * 0 cd /home/ubuntu/AI_Employee && python3 scripts/weekly_ceo_briefing.py >> logs/ceo_briefing.log 2>&1
```

### Cron Schedule Options

| Schedule | Cron Expression | Description |
|----------|----------------|-------------|
| Every Sunday 9 AM | `0 9 * * 0` | Weekly morning briefing |
| Every Sunday 6 PM | `0 18 * * 0` | Weekly evening briefing |
| Every Monday 9 AM | `0 9 * * 1` | Start of week briefing |
| First of month 9 AM | `0 9 1 * *` | Monthly briefing |

### Full Cron Entry with Logging

```bash
# Every Sunday at 9:00 AM
0 9 * * 0 cd /home/ubuntu/AI_Employee && /usr/bin/python3 scripts/weekly_ceo_briefing.py >> logs/ceo_briefing.log 2>&1

# Every Sunday at 9:00 AM with email notification on error
0 9 * * 0 cd /home/ubuntu/AI_Employee && /usr/bin/python3 scripts/weekly_ceo_briefing.py >> logs/ceo_briefing.log 2>&1 || mail -s "CEO Briefing Failed" admin@example.com < logs/ceo_briefing.log
```

---

## Windows Task Scheduler

### For Windows Users

1. Open Task Scheduler (`taskschd.msc`)
2. Create Basic Task
3. Name: "CEO Weekly Briefing"
4. Trigger: Weekly → Sunday
5. Action: Start a program
6. Program: `python`
7. Arguments: `scripts\weekly_ceo_briefing.py`
8. Start in: `C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier`

---

## PM2 Setup (Alternative)

### Using PM2 Process Manager

```bash
# Create a cron job configuration
cat > ecoy_briefing_cron.json << 'EOF'
{
  "name": "ceo-weekly-briefing",
  "cron": "0 9 * * 0",
  "script": "scripts/weekly_ceo_briefing.py",
  "cwd": "/home/ubuntu/AI_Employee",
  "python": "/usr/bin/python3",
  "error_file": "logs/ceo_briefing_error.log",
  "out_file": "logs/ceo_briefing_output.log",
  "merge_logs": true
}
EOF

# Load into PM2
pm2 start ceo_briefing_cron.json

# Save PM2 configuration
pm2 save
```

---

## Verification

### Check Cron is Running

```bash
# List current cron jobs
crontab -l

# Check briefing log
tail -f logs/ceo_briefing.log

# Verify briefing was created
ls -la AI_Employee_Vault/Briefings/
```

### Test Cron Manually

```bash
# Run the exact command that cron would run
cd /home/ubuntu/AI_Employee && python3 scripts/weekly_ceo_briefing.py
```

---

## Briefing Content

### Data Sources

| Data | Source |
|------|--------|
| Completed Tasks | `AI_Employee_Vault/Done/*.md` |
| Financial Data | `AI_Employee_Vault/Accounting/*.md` |
| Pending Approvals | `AI_Employee_Vault/Pending_Approval/` |
| Errors | `AI_Employee_Vault/Errors/*.md` |
| Inbox Items | `AI_Employee_Vault/Inbox/*.md` |
| System Health | `AI_Employee_Vault/Logs/system_health.md` |

### Report Sections

1. **Executive Summary** - Quick stats dashboard
2. **Completed Tasks** - Task breakdown by type
3. **Financial Summary** - Income, expenses, balance
4. **Pending Approvals** - Items awaiting review
5. **Issues & Errors** - System problems
6. **Recommendations** - Actionable insights
7. **System Status** - Component health

---

## Customization

### Change Briefing Day

Edit the cron schedule:

```bash
# Monday
0 9 * * 1

# Friday
0 9 * * 5

# Daily
0 9 * * *
```

### Change Briefing Time

```bash
# 6 AM
0 6 * * 0

# Noon
0 12 * * 0

# 6 PM
0 18 * * 0
```

### Custom Output Location

```bash
python scripts/weekly_ceo_briefing.py --output /custom/path/briefing.md
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Briefing not generated | Check `logs/ceo_briefing.log` for errors |
| Cron not running | Verify crontab with `crontab -l` |
| Permission denied | Run `chmod +x scripts/weekly_ceo_briefing.py` |
| Python not found | Use full path: `/usr/bin/python3` |
| Empty briefing | Check data source folders have content |

### Debug Mode

```bash
# Run with verbose output
python scripts/weekly_ceo_briefing.py --preview

# Check logs
tail -50 logs/ceo_briefing.log

# Test data sources
ls -la AI_Employee_Vault/Done/
ls -la AI_Employee_Vault/Accounting/
ls -la AI_Employee_Vault/Pending_Approval/
```

---

## Integration with Work-Zone Architecture

The CEO Briefing integrates seamlessly with the Cloud/Local Work-Zone system:

### Cloud VM (Remote)
- Generates briefing from shared vault data
- Runs via cron automatically
- Reads synchronized vault folders

### Local Machine
- Can also generate briefings manually
- Has access to same vault data via sync
- Useful for ad-hoc reports

### Synchronization

Both systems generate briefings from the same source data due to Git-based vault synchronization. The briefing script is idempotent - running it multiple times for the same date will overwrite the previous briefing.

---

## Example Workflow

```
Sunday 9:00 AM
    │
    ▼
Cron triggers weekly_ceo_briefing.py
    │
    ├─▶ Reads /Done folder → Counts completed tasks
    ├─▶ Reads /Accounting → Calculates financials
    ├─▶ Reads /Pending_Approval → Lists pending items
    ├─▶ Reads /Errors → Identifies issues
    │
    ▼
Generates formatted report
    │
    ▼
Saves to /Briefings/YYYY-MM-DD_CEO_Briefing.md
    │
    ▼
Logs to logs/ceo_briefing.log
```

---

## Quick Reference

```bash
# Manual run
python scripts/weekly_ceo_briefing.py

# Preview mode
python scripts/weekly_ceo_briefing.py --preview

# Specific date
python scripts/weekly_ceo_briefing.py --date 2026-03-26

# View latest
cat AI_Employee_Vault/Briefings/$(ls -t AI_Employee_Vault/Briefings/ | head -1)

# Check logs
tail -f logs/ceo_briefing.log

# Setup cron
crontab -e
# Add: 0 9 * * 0 cd /path/to/project && python3 scripts/weekly_ceo_briefing.py >> logs/ceo_briefing.log 2>&1

# Verify cron
crontab -l
```

---

## Summary

| Component | Status |
|-----------|--------|
| Script | ✅ `scripts/weekly_ceo_briefing.py` |
| Output Folder | ✅ `AI_Employee_Vault/Briefings/` |
| Example Output | ✅ `2026-03-26_CEO_Briefing.md` |
| Cron Ready | ✅ Sunday 9 AM schedule |
| Documentation | ✅ This file |

The CEO Weekly Briefing system is ready for deployment!

---

*For questions or issues, check logs/ceo_briefing.log*
