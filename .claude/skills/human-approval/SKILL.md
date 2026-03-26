# human-approval

Monitor approval requests and block execution until human decision.

---

## Purpose

Continuously monitors `AI_Employee_Vault/Needs_Approval/` for new approval requests, waits for human input (APPROVED/REJECTED), and renames files based on outcome.

---

## Usage

```bash
# Monitor continuously (default)
python scripts/request_approval.py

# Custom timeout (in minutes)
python scripts/request_approval.py --timeout 30

# Single check mode
python scripts/request_approval.py --once

# Show status
python scripts/request_approval.py --status
```

---

## Behavior

### Monitoring Loop

1. Scans `AI_Employee_Vault/Needs_Approval/` for pending files
2. For each pending file:
   - Polls for status change every 5 seconds
   - Waits up to configured timeout (default: 1 hour)
   - Renames file based on outcome
3. Continues monitoring for new requests

### File Renaming

| Outcome | New Extension |
|---------|---------------|
| Approved | `.approved` |
| Rejected | `.rejected` |
| Timeout | `.timeout` |

### Approval File Format

```markdown
# Approval Request

Action: Send email to client
Timestamp: 2026-02-24 14:30:00
Status: PENDING

---
To APPROVE: Change Status to APPROVED
To REJECT: Change Status to REJECTED
---
```

---

## Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `--timeout` | 60 | Minutes before timeout |
| `--interval` | 5 | Seconds between status checks |

---

## Logging

All actions logged to `logs/actions.log`:

```
2026-02-24 01:00:00 | INFO | MONITOR_STARTED
2026-02-24 01:00:05 | INFO | PENDING_FOUND | approval_20260224_010000.md
2026-02-24 01:00:30 | INFO | APPROVAL_GRANTED | approval_20260224_010000.md.approved
2026-02-24 01:00:30 | INFO | PENDING_FOUND | approval_20260224_010015.md
```

---

## Outputs

- `APPROVED: <filename>` - Request approved
- `REJECTED: <filename>` - Request rejected
- `TIMEOUT: <filename>` - Request timed out
- `ERROR: <reason>` - System error
