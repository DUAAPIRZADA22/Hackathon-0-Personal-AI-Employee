# silver-schedular

Orchestrate vault-watcher and task-planner in continuous execution loop.

---

## Purpose

The Silver Scheduler is the main orchestration layer for the AI Employee. It runs the vault-watcher and task-planner skills at configured intervals, manages logging with rotation, and prevents duplicate instances.

---

## Usage

```bash
# Run continuously (daemon mode)
python scripts/run_ai_employee.py --daemon

# Single execution
python scripts/run_ai_employee.py --once

# Show status
python scripts/run_ai_employee.py --status

# Custom interval (default: 5 minutes)
python scripts/run_ai_employee.py --daemon --interval 10
```

---

## Modes

| Mode | Description |
|------|-------------|
| `--daemon` | Run continuous loop until stopped |
| `--once` | Execute once and exit |
| `--status` | Show active tasks and Inbox count |

---

## Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `--interval` | 5 | Minutes between cycles |
| `--log-path` | logs/ai_employee.log | Log file location |
| `--max-log-size` | 5MB | Rotate log at this size |
| `--lock-file` | .ai_employee.lock | Instance lock file |

---

## Workflow

Each scheduler cycle:

1. **Vault Watcher** - Scan Inbox for new files
2. **Task Planner** - Create plans for unprocessed tasks
3. **Log** - Record all actions to ai_employee.log
4. **Sleep** - Wait for next interval
5. **Repeat** (daemon mode only)

---

## Status Output

```
==================================================
           AI EMPLOYEE STATUS
==================================================

[Inbox]
  Files: 2
  - task_001.md
  - task_002.md

[Needs Action]
  Files: 3
  - Plan_20260224_010000.md
  - Plan_20260224_013000.md
  - approval_20260224_014500.md

[Active Plans]
  Total: 2

[Log]
  File: logs/ai_employee.log
  Size: 1.2MB

[Scheduler]
  Status: Running
  Interval: 5 minutes
  Uptime: 2h 15m

==================================================
```

---

## Lock File

Prevents multiple instances:

- Location: `.ai_employee.lock`
- Contains PID of running process
- Automatically removed on clean exit
- Manual removal required if crash occurs

---

## Log Rotation

Logs rotate automatically at 5MB:

- Current: `logs/ai_employee.log`
- Rotated: `logs/ai_employee.log.1`, `.2`, etc.
- Maximum 5 rotated logs kept

---

## Process Flow

```
┌─────────────────┐
│  Start Cycle    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Vault Watcher   │ → Scan Inbox
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Task Planner    │ → Create Plans
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Log Results    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Sleep (5min)   │
└────────┬────────┘
         │
         └──► Repeat (daemon mode)
```
