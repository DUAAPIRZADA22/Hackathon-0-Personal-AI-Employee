# File Watcher - Quick Reference

> Bronze Tier AI Employee - Inbox Monitoring System

---

## Overview

The `file_watcher.py` script monitors the `Inbox/` folder and automatically creates task files in `Needs_Action/` whenever a new file is detected.

---

## How to Use

### Starting the File Watcher

```bash
python file_watcher.py
```

You will see:

```
==================================================
  BRONZE TIER - FILE WATCHER
==================================================
Started: 2026-02-20 00:00:00
Monitoring: Inbox/
Output: Needs_Action/
Check interval: 5 seconds
==================================================

Waiting for new files...
```

### Stopping the File Watcher

Press `Ctrl+C` to stop the script gracefully.

---

## Workflow

```
User drops file in Inbox/
          ↓
File Watcher detects new file
          ↓
Task file created in Needs_Action/
          ↓
User reviews and takes action
```

---

## Task File Format

When a new file is detected, a task file is created:

```markdown
---
type: file_review
status: pending
source: inbox
filename: document.pdf
created_at: 2026-02-20 00:00:00
---

# TASK-001 - Review File

**Source**: Inbox
**Filename**: document.pdf
**Created**: 2026-02-20 00:00:00

## Task: Review File

A new file has been added to the Inbox folder.

### Action Items

- [ ] Review the file in `Inbox/document.pdf`
- [ ] Decide what action is needed
- [ ] Update task status accordingly

## Notes

Add your analysis and action plan here.
```

---

## Features

| Feature | Description |
|---------|-------------|
| **Duplicate Prevention** | Files are tracked in `Logs/processed_files.txt` |
| **Auto-Restart Safe** | Remembers processed files across restarts |
| **Modular Design** | Easy to extend with new functionality |
| **Clean Logging** | Clear console output for monitoring |

---

## Configuration

Edit these values in `file_watcher.py`:

```python
CHECK_INTERVAL = 5  # Seconds between checks
```

---

## File Structure

```
bronze-tier/
├── file_watcher.py          # Main watcher script
├── Inbox/                   # Drop files here
├── Needs_Action/            # Task files created here
└── Logs/
    └── processed_files.txt  # Tracks processed files
```

---

*Part of the Bronze Tier AI Employee System*
