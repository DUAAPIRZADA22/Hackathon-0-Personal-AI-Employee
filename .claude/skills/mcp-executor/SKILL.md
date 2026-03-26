# mcp-executor

Execute external actions through local agent skills with human-in-the-loop approval.

---

## Purpose

The MCP Executor serves as the action layer for the AI Employee. It receives structured execution requests from the watcher or scheduler, validates required approvals, and executes actions through local agent skills.

---

## Supported Actions

| Action | Skill | Description |
|--------|-------|-------------|
| `gmail_send` | gmail-send | Send email via SMTP |
| `linkedin_post` | linkedin-post | Publish LinkedIn text post |

---

## Usage

```bash
python scripts/mcp_executor.py --action gmail_send --to "user@example.com" --subject "Hello" --body "Message"
```

```bash
python scripts/mcp_executor.py --action linkedin_post --content "Post content here"
```

---

## Request Format

### Gmail Send
```bash
--action gmail_send
--to recipient@example.com
--subject "Email subject"
--body "Email body"
```

### LinkedIn Post
```bash
--action linkedin_post
--content "Post content"
```

---

## Approval Workflow

Before execution, the executor checks `AI_Employee_Vault/Needs_Approval/`:

1. **No approval file** → Action requires human approval, create request
2. **Approval file with PENDING** → Wait for status change
3. **Approval file with APPROVED** → Proceed with execution
4. **Approval file with REJECTED** → Abort and log

---

## Logging

All actions are logged to `logs/actions.log`:

```
2026-02-24 01:00:00 | INFO | ACTION_REQUESTED | gmail_send
2026-02-24 01:00:01 | INFO | APPROVAL_CHECK | No approval file found
2026-02-24 01:00:01 | INFO | APPROVAL_WAITING | Waiting for human approval
2026-02-24 01:00:15 | INFO | APPROVAL_GRANTED | Executing action
2026-02-24 01:00:16 | INFO | ACTION_SUCCESS | gmail_send completed
```

---

## Environment Variables

Required for actions:

```bash
# For gmail_send
export EMAIL_ADDRESS="your_email@gmail.com"
export EMAIL_PASSWORD="your_app_password"

# For linkedin_post
export LINKEDIN_EMAIL="your_email@example.com"
export LINKEDIN_PASSWORD="your_password"
```

---

## Error Handling

- Missing environment variables → `ERROR: Missing credentials`
- Approval rejected → `ERROR: Action rejected by human`
- Execution failure → `ERROR: Action failed`
- Timeout → `ERROR: Approval timeout`
