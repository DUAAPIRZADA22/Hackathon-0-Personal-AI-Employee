# log-watcher

Continuously monitor AI Employee logs for patterns and trigger autonomous workflows.

---

## Purpose

Runs an autonomous loop that monitors log files, detects significant patterns, and initiates appropriate responses including human approval for sensitive events.

---

## Integration with Scheduler

Add to silver-schedular execution cycle:

```python
# In run_ai_employee.py, after task processing:
python scripts/log_watcher.py --once
```

Or run independently:

```bash
# Continuous mode
python scripts/log_watcher.py --daemon

# Single scan
python scripts/log_watcher.py --once
```

---

## Monitored Log Files

| Log File | What We Watch For |
|----------|-------------------|
| `logs/actions.log` | Task completions, failures |
| `logs/errors.log` | Error patterns |
| `AI_Employee_Vault/Logs/business.log` | Business activities |

---

## Pattern Detection Rules

### Informational (Log Only)
- Task completions
- Successful operations
- Routine activities

### Warning (Log + Notify)
- Task failures
- Retry attempts
- Missing files

### Critical (Require Human Approval)
- Authentication failures
- Permission errors
- Data access violations
- External service failures

---

## Autonomous Loop Workflow

1. **Scan** all configured log files
2. **Detect** new entries since last scan
3. **Classify** each entry (Info/Warning/Critical)
4. **Respond** based on classification:
   - Info: Log only
   - Warning: Log + trigger error-recovery
   - Critical: Log + create human-approval request
5. **Sleep** for configured interval
6. **Repeat** from step 1

---

## Safety Rules

- Never modify log files (read-only)
- Never block other processes
- Handle missing logs gracefully
- Prevent duplicate processing
- Rate-limit notifications

---

## Approval Integration

For critical patterns:

1. Create approval request in `AI_Employee_Vault/Needs_Approval/`
2. Include pattern details and timestamp
3. Block until human responds
4. Execute action based on approval decision

---

## Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `--interval` | 60 | Seconds between scans |
| `--daemon` | False | Run continuously |
| `--once` | False | Single scan only |

---

## Structured Logging

All watcher activity logged to `logs/log_watcher.log`:

```
[YYYY-MM-DD HH:MM:SS] SCAN | Scanned 3 log files | Found 5 new entries
[YYYY-MM-DD HH:MM:SS] PATTERN | WARNING | Task failure detected
[YYYY-MM-DD HH:MM:SS] ACTION | Triggered error-recovery
[YYYY-MM-DD HH:MM:SS] APPROVAL | CRITICAL | Created approval request
```

---

## Error Handling

| Situation | Behavior |
|-----------|----------|
| Missing log file | Log warning, continue monitoring |
| Permission denied | Log error, continue |
| Parse error | Skip entry, log warning |
| Approval timeout | Leave pending, notify |

---

## Output Messages

| Message | Meaning |
|---------|---------|
| `SCAN_COMPLETE` | Log scan finished |
| `PATTERN_DETECTED <type>` | Pattern found |
| `APPROVAL_CREATED` | Critical approval request created |
| `ERROR: <reason>` | Operation failed |
