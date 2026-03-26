# ceo-briefing

Generate weekly executive reports for CEO review.

---

## Purpose

Automatically compile a comprehensive weekly briefing report at `AI_Employee_Vault/Reports/CEO_weekly.md`. Aggregates data from all AI Employee systems.

---

## When to Run

**Schedule:** Weekly via silver-schedular

Recommended: Every Monday at 9:00 AM

```bash
# Cron job (Linux/Mac)
0 9 * * 1 cd /path/to/project && python scripts/ceo_briefing.py

# Windows Task Scheduler
# Trigger: Weekly, Mondays at 9:00 AM
# Action: python scripts\ceo_briefing.py
```

---

## Report Contents

### 1. Tasks Completed
Count of files in `AI_Employee_Vault/Done/`

### 2. Communication Activity
- Emails sent (from `logs/actions.log`)
- LinkedIn posts (from `logs/actions.log`)

### 3. Pending Approvals
Count of files in `AI_Employee_Vault/Needs_Approval/`

### 4. Financial Summary
- Total income
- Total expense
- Net balance

### 5. System Health
- Folder structure check
- Log activity check
- Overall status (OK / WARNING)

---

## Usage

```bash
# Generate weekly report
python scripts/ceo_briefing.py
```

---

## Report Location

`AI_Employee_Vault/Reports/CEO_weekly.md`

Previous report is overwritten each run.

---

## Data Sources

| Source | Location | What |
|--------|----------|------|
| Completed tasks | `Done/` | Count .md files |
| Email log | `logs/actions.log` | Count EMAIL_SENT |
| LinkedIn log | `logs/actions.log` | Count LINKEDIN_POST |
| Approvals | `Needs_Approval/` | Count files |
| Accounting | `Accounting/Current_Month.md` | Totals |

---

## Error Handling

| Situation | Behavior |
|-----------|----------|
| Missing Done folder | Report: 0 tasks completed |
| Missing logs | Report: Communication data unavailable |
| Missing accounting file | Report: Financial data unavailable |
| Missing Needs_Approval | Report: 0 pending approvals |

---

## Output Format

Clean markdown with sections:
- Header with date
- Summary metrics
- Detailed breakdowns
- Health status
- Footer with timestamp
