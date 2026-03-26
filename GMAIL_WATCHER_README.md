# Gmail IMAP Watcher - Setup Guide

Automatically convert incoming Gmail emails into AI Employee tasks.

---

## Overview

The Gmail IMAP Watcher monitors your Gmail inbox and automatically converts incoming emails into structured task files in the `AI_Employee_Vault/Inbox` folder. This enables your AI Employee to process email-based tasks autonomously.

---

## Quick Setup (5 minutes)

### Step 1: Enable 2-Factor Authentication

1. Go to [Google Account Security](https://myaccount.google.com/security)
2. Enable "2-Step Verification" if not already enabled

### Step 2: Generate App Password

1. Go to [App Passwords](https://myaccount.google.com/apppasswords)
2. Sign in if prompted
3. Select:
   - **App**: Mail
   - **Device**: Other (Custom name) → "AI Employee"
4. Click **Generate**
5. Copy the 16-character password (example: `abcd efgh ijkl mnop` → use as `abcdefghijklmnop`)

### Step 3: Configure Environment Variables

Create or update your `.env` file:

```bash
EMAIL_ADDRESS=your-email@gmail.com
EMAIL_PASSWORD=your-16-character-app-password-without-spaces
```

**Example:**
```bash
EMAIL_ADDRESS=john.doe@gmail.com
EMAIL_PASSWORD=abcdefghiejlmnop
```

### Step 4: Test Connection

```bash
python scripts/watch_gmail.py --test
```

Expected output:
```
✅ Connection successful!
Available folders:
  - INBOX
  - Sent
  - Drafts
  ...

✅ Gmail IMAP is ready!
```

### Step 5: Start Watching

```bash
# Single scan (test)
python scripts/watch_gmail.py --once

# Continuous watching
python scripts/watch_gmail.py

# Or run in background
python scripts/watch_gmail.py &
```

---

## Commands

| Command | Description |
|---------|-------------|
| `python scripts/watch_gmail.py` | Run continuous watcher |
| `python scripts/watch_gmail.py --once` | Single scan, then exit |
| `python scripts/watch_gmail.py --status` | Show watcher status |
| `python scripts/watch_gmail.py --test` | Test IMAP connection |

---

## How It Works

```
┌─────────────┐     IMAP      ┌──────────────────┐
│   Gmail     │ ◄────────────┤  Gmail Watcher   │
│  Inbox      │              │  Script          │
└─────────────┘              └────────┬─────────┘
                                       │
                                       │ Creates Task
                                       ▼
                              ┌──────────────────┐
                              │  AI Employee     │
                              │  Vault / Inbox   │
                              └──────────────────┘
```

### Email Processing Flow

1. **Connect** to Gmail via IMAP (port 993, SSL)
2. **Search** for recent emails (last 24 hours on first run)
3. **Filter** out already processed emails
4. **Extract** subject, sender, body, date
5. **Analyze** for priority and task type
6. **Create** markdown task file in `AI_Employee_Vault/Inbox/`
7. **Track** processed email IDs to avoid duplicates

---

## Task File Format

Each email becomes a task file like:

```
AI_Employee_Vault/Inbox/email_20260317_143022_Important_Update.md
```

Content:
```markdown
# [Email Subject]

---

## Email Details

| Field | Value |
|-------|-------|
| **From** | Sender Name <email@example.com> |
| **Date** | Tue, 17 Mar 2026 14:30:22 +0000 |
| **Message ID** | <unique-id@mail.gmail.com> |

---

## Task Information

| Field | Value |
|-------|-------|
| **Task Type** | Email |
| **Priority** | High |
| **Source** | Gmail IMAP Watcher |

---

## Email Content

[Plain text email body here]

---

## Action Items

- [ ] Review email and determine required actions
- [ ] Respond to sender if needed
```

---

## Priority Detection

### High Priority
- Subject contains: `urgent`, `asap`, `immediately`, `emergency`, `critical`
- Sender appears to be a boss/manager

### Medium Priority
- Subject contains: `important`, `priority`, `review`, `deadline`

### Low Priority
- Default for all other emails

---

## Task Type Detection

| Type | Keyword Triggers |
|------|------------------|
| Email | reply, respond, email back |
| Meeting | meeting, call, zoom, schedule |
| Document | document, report, proposal, write |
| Review | review, approve, feedback |
| Research | research, find, investigate |
| Technical | bug, fix, code, develop |
| Sales | sales, lead, customer, client |
| Admin | admin, schedule, organize |

---

## Troubleshooting

### ❌ "IMAP login failed"

**Causes:**
1. Using regular password instead of App Password
2. 2-Factor Authentication not enabled
3. IMAP not enabled in Gmail

**Fix:**
```
1. Enable 2FA: https://myaccount.google.com/security
2. Get App Password: https://myaccount.google.com/apppasswords
3. Enable IMAP: Gmail Settings → Forwarding and POP/IMAP → Enable IMAP
```

### ❌ "No new emails to process"

**Causes:**
1. No emails in the lookback period (default: 24 hours)
2. All emails already processed

**Fix:**
```bash
# Reset processed emails database
rm logs/processed_emails.json

# Or check for emails further back
# Edit scripts/watch_gmail.py and change INITIAL_LOOKBACK_HOURS
```

### ❌ "Cannot create task file"

**Fix:**
```bash
# Ensure Inbox directory exists
mkdir -p AI_Employee_Vault/Inbox

# Check permissions
ls -la AI_Employee_Vault/
```

### ❌ Script keeps stopping

**Fix:**
```bash
# Run in background with nohup
nohup python scripts/watch_gmail.py > logs/gmail_watcher.out 2>&1 &

# Or use the scheduler integration
```

---

## Integration with AI Employee

### Option 1: Manual Integration

Add to your main workflow:

```python
import subprocess

# In your main loop, after processing vault inbox
subprocess.run(["python", "scripts/watch_gmail.py", "--once"])
```

### Option 2: Scheduler Integration

Add to `scripts/run_ai_employee.py`:

```python
# In the main processing loop
def process_all_sources():
    # Process vault inbox
    process_vault_inbox()

    # Process Gmail
    subprocess.run([sys.executable, "scripts/watch_gmail.py", "--once"])
```

### Option 3: Separate Background Process

Run as a separate background process:

```bash
# Terminal 1: Gmail watcher
python scripts/watch_gmail.py &

# Terminal 2: AI Employee
python scripts/run_ai_employee.py --daemon
```

---

## Files Created

| File | Purpose |
|------|---------|
| `scripts/watch_gmail.py` | Main watcher script |
| `.claude/skills/gmail-watcher/SKILL.md` | Skill definition |
| `logs/gmail_watcher.log` | Watcher activity log |
| `logs/processed_emails.json` | Email ID database |

---

## Security Best Practices

1. **Never commit** `.env` to version control
2. **Use App Passwords** instead of regular passwords
3. **Rotate App Passwords** periodically
4. **Read-only access** - emails are never deleted
5. **Secure your tokens** - keep `.env` file private

---

## Example Output

```
$ python scripts/watch_gmail.py

[2026-03-17 14:30:22] INFO  | ============================================================
[2026-03-17 14:30:22] INFO  | Gmail IMAP Watcher Started
[2026-03-17 14:30:22] INFO  | Inbox Path: AI_Employee_Vault/Inbox
[2026-03-17 14:30:22] INFO  | Scan Interval: 60s
[2026-03-17 14:30:22] INFO  | ============================================================
[2026-03-17 14:30:22] INFO  | Loaded 47 previously processed emails
[2026-03-17 14:30:22] INFO  | ----------------------------------------
[2026-03-17 14:30:22] INFO  | Starting email scan...
[2026-03-17 14:30:23] INFO  | Connected to imap.gmail.com as user@gmail.com
[2026-03-17 14:30:24] INFO  | Found 50 emails since 16-Mar-2026
[2026-03-17 14:30:24] INFO  | Processing 3 new email(s)
[2026-03-17 14:30:25] INFO  | Created task: email_20260317_143025_Urgent_Update.md
[2026-03-17 14:30:25] INFO  | Created task: email_20260317_143026_Meeting_Request.md
[2026-03-17 14:30:26] INFO  | Created task: email_20260317_143026_Invoice_Pending.md
[2026-03-17 14:30:26] INFO  | ✅ Created 3 task(s) from email(s)
```

---

## Next Steps

After setup is complete:

1. ✅ Test with `--once` flag to verify task creation
2. ✅ Check `AI_Employee_Vault/Inbox/` for generated task files
3. ✅ Verify AI Employee processes the email tasks
4. ✅ Run continuously with `--daemon` or via scheduler

For more information, see the skill definition:
`.claude/skills/gmail-watcher/SKILL.md`
