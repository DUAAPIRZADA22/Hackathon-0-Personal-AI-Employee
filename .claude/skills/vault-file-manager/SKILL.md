# vault-file-manager

Move task files between vault workflow directories.

---

## Directory Structure

```
AI_Employee_Vault/
├── Inbox/          # New tasks arrive here
├── Needs_Action/   # Tasks requiring work
└── Done/           # Completed tasks
```

---

## Usage

```bash
python .claude/skills/vault-file-manager/scripts/move_task.py --file task.md --to Done
```

Valid destinations: `Inbox`, `Needs_Action`, `Done`

---

## Outputs

- `MOVE_SUCCESS` - File moved successfully
- `ERROR: <reason>` - Move failed

---

## Behavior

- Validates source file exists
- Validates destination directory
- Prevents overwriting existing files
- Preserves original filename
