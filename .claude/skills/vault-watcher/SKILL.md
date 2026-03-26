# vault-watcher

Automatically monitors the Inbox folder and triggers AI workflows when new markdown files arrive.

---

## Overview

This skill runs a continuous background watcher that detects new `.md` files in the `AI_Employee_Vault/Inbox` directory and automatically processes them through the AI employee workflow.

---

## Requirements

- Python 3.8+
- `watchdog` library (optional, for event-based watching)

---

## Usage

### Start the watcher

```bash
python scripts/watch_inbox.py
```

### Run once (single check)

```bash
python scripts/watch_inbox.py --once
```

---

## Behavior

### Watcher Loop

1. **Scan Inbox** - Lists all `.md` files in `AI_Employee_Vault/Inbox`
2. **Check Duplicates** - Compares against processed files database
3. **Process New Files** - Triggers AI workflow for unprocessed files
4. **Sleep** - Waits 10-30 seconds before next scan
5. **Repeat** - Runs continuously until interrupted

### Duplicate Protection

- Maintains `logs/processed_files.json` with SHA256 hashes of processed files
- On restart, previously processed files are skipped
- Only truly new files trigger the workflow

### Logging

All actions are appended to `logs/actions.log`:

```
2026-02-24 00:30:15 | DETECTED | task_001.md
2026-02-24 00:30:16 | PROCESSING | task_001.md
2026-02-24 00:30:18 | COMPLETED | task_001.md | Moved to Needs_Action/
```

---

## Error Handling

- Invalid files are logged but don't crash the watcher
- Network errors trigger retry after next sleep cycle
- All exceptions are caught and logged to `logs/actions.log`

---

## Configuration

Edit `scripts/watch_inbox.py` to modify:

- `SCAN_INTERVAL` - Default: 20 seconds
- `INBOX_PATH` - Default: `AI_Employee_Vault/Inbox`
- `LOG_PATH` - Default: `logs/actions.log`
- `PROCESSED_DB` - Default: `logs/processed_files.json`

---

## Output

The watcher does not produce output directly. It:

- Logs all actions to `logs/actions.log`
- Updates processed files database
- Invokes the AI workflow which produces its own output
