# Process Tasks - Agent Skill

> Bronze Tier AI Employee - Task Processing Behavior

---

## Overview

The `process_tasks_skill.py` module implements the **"Process tasks"** command behavior. When invoked, it automatically processes all tasks in the `Needs_Action/` folder through a defined 7-step workflow.

---

## The 7-Step Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                    PROCESS TASKS WORKFLOW                       │
└─────────────────────────────────────────────────────────────────┘

  1️⃣ OPEN NEEDS_ACTION
     │
     ├── Scan Needs_Action/ folder
     └── List all .md task files
     │
  2️⃣ READ TASK FILES
     │
     ├── Parse YAML frontmatter
     └── Extract: type, status, source, filename
     │
  3️⃣ UNDERSTAND TASK
     │
     ├── Identify task type
     └── Determine required action
     │
  4️⃣ MARK COMPLETED
     │
     ├── status: pending → status: completed
     └── Add completed_at timestamp
     │
  5️⃣ MOVE TO DONE
     │
     ├── Write updated content to Done/
     └── Delete original (no duplicates)
     │
  6️⃣ UPDATE DASHBOARD
     │
     ├── Add to Completed Tasks table
     └── Remove from Pending Tasks table
     │
  7️⃣ LOG COMPLETION
     │
     └── Append entry to System_Log.md
```

---

## Usage

### Command Line

```bash
python process_tasks_skill.py
```

### Programmatic Integration

```python
from process_tasks_skill import process_tasks

# Process all pending tasks
stats = process_tasks()
print(f"Processed: {stats['successful']}/{stats['total']}")
```

---

## Example Output

```
==================================================
  BRONZE TIER - PROCESS TASKS
==================================================
Started: 2026-02-20 14:30:00

[INFO] Found 2 task file(s) in Needs_Action

[PROCESSING] TASK-001.md
  Type: file_review
  Status: pending
  Status updated: pending -> completed
[OK] Moved TASK-001.md to Done
[OK] Updated Dashboard.md
[OK] Updated System_Log.md
[SUCCESS] Task completed: TASK-20250220-143000_document.pdf.md

==================================================
  PROCESSING SUMMARY
==================================================
Total tasks: 2
Successful: 2
Failed: 0
Completed: 2026-02-20 14:30:05
==================================================
```

---

## Module Structure

### Core Functions

| Function | Purpose | Step |
|----------|---------|------|
| `get_task_files()` | Get all task files from Needs_Action | 1 |
| `parse_task_file()` | Read and parse task metadata | 2 |
| `understand_task()` | Analyze task requirements | 3 |
| `mark_task_completed()` | Update status to completed | 4 |
| `move_to_done_folder()` | Move file to Done folder | 5 |
| `update_dashboard()` | Update Dashboard.md | 6 |
| `append_to_system_log()` | Log completion | 7 |
| `process_tasks()` | Main entry point | All |

### Helper Functions

| Function | Purpose |
|----------|---------|
| `get_folder_path()` | Resolve relative paths |
| `get_current_timestamp()` | Format timestamps |
| `ensure_folders_exist()` | Create folders if missing |
| `log_error()` | Log errors to System_Log.md |

---

## Task File Format

Tasks are expected to have YAML frontmatter:

```markdown
---
type: file_review
status: pending
source: inbox
filename: document.pdf
created_at: 2026-02-20 14:30:00
---

# TASK-20250220-143000 - Review File

**Description**: [Task description here]
```

After processing, the task becomes:

```markdown
---
type: file_review
status: completed          ← CHANGED
source: inbox
filename: document.pdf
created_at: 2026-02-20 14:30:00
completed_at: 2026-02-20 14:35:00  ← ADDED
---
```

---

## Error Handling

The skill handles errors gracefully:

| Error Type | Handling |
|------------|----------|
| Missing folder | Creates folder automatically |
| Malformed task | Logs error, continues with other tasks |
| Move failure | Logs error, keeps task in Needs_Action |
| Dashboard update fail | Logs warning, task still moved |
| Log update fail | Continues, task still completed |

All errors are logged to `System_Log.md` for later review.

---

## Integration with AI Employee

To make this a permanent behavior of your AI Employee:

```python
# In your main AI Employee loop
if user_input.lower() == "process tasks":
    from process_tasks_skill import process_tasks
    stats = process_tasks()
    response = f"Processed {stats['successful']} tasks successfully."
```

---

## Requirements

- Python 3.6+ (standard library only)
- No external dependencies

---

*Part of the Bronze Tier AI Employee System*
