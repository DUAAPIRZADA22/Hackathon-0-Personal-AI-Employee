# error-recovery

Handle task execution failures with automatic recovery.

---

## Purpose

Monitor for failed task executions, log errors, move problematic files to Errors folder, and attempt one retry after 5 minutes.

---

## When to Use

Automatically invoked when:
- Task planner fails to create a plan
- Email sending fails
- File operations fail
- Any script returns ERROR status

---

## Recovery Workflow

1. **Detect Error**
   - Monitor script output for `ERROR:` prefix
   - Check exit codes

2. **Log Error**
   - Append to `logs/errors.log`
   - Include timestamp, task, file, error message

3. **Move to Errors**
   - Move related file to `AI_Employee_Vault/Errors/`
   - Prevent duplicate filenames

4. **Wait 5 Minutes**
   - Sleep before retry attempt

5. **Retry Once**
   - Re-execute the original task
   - If success → move file back to workflow
   - If failure → leave in Errors

---

## Error Log Format

```
[YYYY-MM-DD HH:MM:SS] TASK: <task_name> | FILE: <filename> | ERROR: <error_message>
```

---

## Retry Rules

| Condition | Action |
|-----------|--------|
| First failure | Log, move to Errors, schedule retry |
| Retry success | Log recovery, move file back |
| Retry failure | Keep in Errors, no further retries |
| File in Errors with `.retrying` flag | Skip (already retrying) |

---

## Folders

| Folder | Purpose |
|--------|---------|
| `AI_Employee_Vault/Errors/` | Failed task storage |
| `logs/` | Error logs |

---

## Safety Features

- **No infinite loops** - One retry only
- **Duplicate prevention** - Track retrying files
- **Graceful degradation** - Never crash
- **File preservation** - Never overwrite

---

## Usage

```bash
# Handle a failed task
python scripts/error_recovery.py --file task.md --task "task_planner" --error "Processing failed"

# Check errors
cat logs/errors.log

# Retry specific error
python scripts/error_recovery.py --retry-from-errors
```

---

## Output Messages

| Result | Message |
|--------|---------|
| Logged & moved | `ERROR_RECORDED` |
| Retry scheduled | `RETRY_SCHEDULED` |
| Retry success | `RECOVERY_SUCCESS` |
| Retry failed | `RECOVERY_FAILED` |
| Already retrying | `ALREADY_RETRYING` |
