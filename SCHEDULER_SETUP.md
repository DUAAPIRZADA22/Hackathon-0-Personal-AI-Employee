# AI Employee Scheduler Setup

## Overview

The AI Employee Scheduler automatically processes tasks from the Inbox every 5 minutes.

## Quick Start

### Run Once (Test)
```bash
python scripts/run_ai_employee.py
```

### Show Status
```bash
python scripts/run_ai_employee.py --status
```

---

## Scheduled Execution (Automatic)

### Windows - Task Scheduler

1. **Open Task Scheduler**
   - Press `Win + R`, type `taskschd.msc`, press Enter

2. **Create Basic Task**
   - Click "Create Basic Task" on the right
   - Name: `AI Employee`
   - Description: `Automatically process Inbox tasks every 5 minutes`
   - Click Next

3. **Set Trigger**
   - Select "Daily"
   - Click Next

4. **Set Daily Schedule**
   - Start date: Today
   - Start time: 12:00:00 AM
   - Click Next

5. **Advanced Settings** (Important!)
   - Check "Repeat task every: 5 minutes"
   - Check "for a duration of: Indefinitely"
   - Click OK, then Next

6. **Set Action**
   - Select "Start a program"
   - Click Next

7. **Configure Program**
   ```
   Program/script: python
   Add arguments: scripts\run_ai_employee.py
   Start in:        C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier
   ```
   Click Next

8. **Finish**
   - Check "Open the Properties dialog for this task"
   - Click Finish

9. **Additional Settings** (in Properties)
   - General tab: Check "Run whether user is logged in or not"
   - Conditions tab: Uncheck "Start the task only if the computer is on AC power"
   - Click OK

---

### Linux/Mac - Cron Job

1. **Open crontab**
   ```bash
   crontab -e
   ```

2. **Add the following line**
   ```bash
   */5 * * * * cd /path/to/hackathon-0/bronze-tier && python scripts/run_ai_employee.py >> logs/scheduler.log 2>&1
   ```

3. **Save and exit**
   - Nano: `Ctrl+X`, `Y`, `Enter`
   - Vim: `:wq`, `Enter`

4. **Verify cron job**
   ```bash
   crontab -l
   ```

---

## Monitoring

### Check Status
```bash
python scripts/run_ai_employee.py --status
```

### View Logs
```bash
# Windows
type logs\ai_employee.log

# Linux/Mac
tail -f logs/ai_employee.log
```

---

## Troubleshooting

### Windows: Task not running
- Ensure Python is in PATH
- Check "Start in" path is correct
- Look in Task Scheduler History for errors

### Linux/Mac: Cron not working
- Use absolute paths in cron command
- Check cron logs: `grep CRON /var/log/syslog`
- Ensure Python executable path is correct: `which python`

---

## File Structure

```
AI_Employee_Vault/
├── Inbox/              # New tasks arrive here
├── Needs_Action/       # Plans created here
└── Done/               # Completed tasks

logs/
├── ai_employee.log     # Main activity log
├── scheduler.log       # Cron/scheduler output
└── processed_tasks.json # Task database
```

---

## Manual Execution

For testing or one-off runs:

```bash
# Single run
python scripts/run_ai_employee.py

# Continuous (for testing)
python scripts/run_ai_employee.py --daemon
```
