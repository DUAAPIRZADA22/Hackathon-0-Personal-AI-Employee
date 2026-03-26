# Vault Watcher Skill

## Objective
This skill enables the AI employee to automatically detect and process new tasks that arrive in the Inbox folder without manual intervention.

---

## How It Works

The watcher runs as a background process that:

1. **Scans** the `AI_Employee_Vault/Inbox` folder every 10-30 seconds
2. **Detects** new `.md` files that haven't been processed before
3. **Triggers** the AI workflow for each new file
4. **Tracks** processed files to prevent duplicates

---

## Starting the Watcher

```bash
python scripts/watch_inbox.py
```

### Single Scan Mode
Run once and exit (useful for testing):

```bash
python scripts/watch_inbox.py --once
```

---

## Duplicate Protection

The watcher maintains a database at `logs/processed_files.json` containing SHA256 hashes of all processed files. This ensures:

- Files are never processed twice
- Previously processed files are skipped after restart
- Only truly new content triggers the workflow

---

## Logging

All watcher activity is logged to `logs/actions.log`:

```
2026-02-24 00:30:15 | INFO | Vault Watcher Started
2026-02-24 00:30:20 | INFO | DETECTED | task_001.md
2026-02-24 00:30:21 | INFO | TRIGGER | Processing: task_001.md
2026-02-24 00:30:22 | INFO | COMPLETED | task_001.md
2026-02-24 00:30:22 | INFO | PROCESSED | task_001.md
```

---

## Configuration

Edit `scripts/watch_inbox.py` to customize:

| Setting | Default | Description |
|---------|---------|-------------|
| `INBOX_PATH` | `AI_Employee_Vault/Inbox` | Folder to monitor |
| `SCAN_INTERVAL` | 20 | Seconds between scans |
| `LOG_PATH` | `logs/actions.log` | Activity log file |
| `PROCESSED_DB` | `logs/processed_files.json` | Duplicate tracking |

---

## Error Handling

The watcher is designed to run continuously:

- Invalid files are logged but don't crash the watcher
- Workflow errors are caught and logged
- The watcher continues scanning after any error

---

## Stopping the Watcher

Press `Ctrl+C` to stop the watcher gracefully.

**End of Skill**
