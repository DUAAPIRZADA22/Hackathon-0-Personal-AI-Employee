# gmail-watcher

Monitor Gmail inbox via IMAP and automatically convert incoming emails into AI Employee tasks.

---

## Purpose

The Gmail Watcher continuously monitors your Gmail inbox for new emails and automatically creates task files in the `AI_Employee_Vault/Inbox` folder. Each email is converted into a structured markdown task with priority detection and action item extraction.

---

## Quick Start

### 1. Set up Gmail App Password

```
1. Go to: https://myaccount.google.com/apppasswords
2. Sign in to your Google account
3. Select "Mail" → "Other (Custom name)"
4. Name it "AI Employee"
5. Click "Generate"
6. Copy the 16-character password (no spaces)
```

### 2. Configure Environment Variables

Add to your `.env` file:

```bash
EMAIL_ADDRESS=your-email@gmail.com
EMAIL_PASSWORD=your-16-char-app-password
```

### 3. Test Connection

```bash
python scripts/watch_gmail.py --test
```

### 4. Start Watching

```bash
# Run continuously (daemon mode)
python scripts/watch_gmail.py --daemon

# Single scan only
python scripts/watch_gmail.py --once

# Show status
python scripts/watch_gmail.py --status
```

---

## How It Works

### Email to Task Conversion

When a new email is detected, the watcher:

1. **Extracts email metadata**:
   - Subject
   - Sender (name + email)
   - Date/Time
   - Message ID

2. **Analyzes content**:
   - Detects task type (Email, Meeting, Document, Review, Research, Technical, Sales, Admin)
   - Determines priority (High, Medium, Low) based on keywords
   - Extracts plain text body (ignores HTML)

3. **Creates task file**:
   ```
   AI_Employee_Vault/Inbox/email_20260317_143022_Subject_Here.md
   ```

### Task Template

```markdown
# [Email Subject]

---

## Email Details

| Field | Value |
|-------|-------|
| **From** | Sender Name <email@example.com> |
| **Date** | [Timestamp] |
| **Message ID** | [Unique ID] |

---

## Task Information

| Field | Value |
|-------|-------|
| **Task Type** | [Detected Type] |
| **Priority** | [Detected Priority] |
| **Source** | Gmail IMAP Watcher |

---

## Email Content

[Email body text]

---

## Action Items

- [ ] Review email and determine required actions
- [ ] Respond to sender if needed
```

---

## Priority Detection

### High Priority
- Keywords: `urgent`, `asap`, `immediately`, `emergency`, `critical`
- Senders from "important" domains

### Medium Priority
- Keywords: `important`, `priority`, `review`, `deadline`

### Low Priority
- Everything else

---

## Task Type Detection

| Type | Triggers |
|------|----------|
| Email | reply to, respond to, email back |
| Meeting | meeting, call, zoom, schedule |
| Document | document, report, proposal, write |
| Review | review, approve, feedback, check |
| Research | research, find, look up, investigate |
| Technical | bug, fix, code, develop |
| Sales | sales, lead, customer, client |
| Admin | admin, schedule, organize, file |

---

## Integration with Scheduler

Add to the main scheduler loop (`scripts/run_ai_employee.py`):

```python
# After processing vault inbox, also check Gmail
subprocess.run([sys.executable, "scripts/watch_gmail.py", "--once"])
```

---

## Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `SCAN_INTERVAL` | 60 | Seconds between email checks |
| `INITIAL_LOOKBACK_HOURS` | 24 | Hours to look back on first run |
| `IMAP_SERVER` | imap.gmail.com | Gmail IMAP server |
| `IMAP_PORT` | 993 | IMAP SSL port |

---

## Database

Processed emails are tracked in `logs/processed_emails.json`:

```json
{
  "last_updated": "2026-03-17T14:30:00",
  "processed_ids": ["12345", "12346", "12347"]
}
```

This prevents duplicate task creation.

---

## Logging

All watcher activity is logged to `logs/gmail_watcher.log`:

```
[2026-03-17 14:30:22] INFO  | Connected to imap.gmail.com as user@gmail.com
[2026-03-17 14:30:23] INFO  | Found 47 emails since 16-Mar-2026
[2026-03-17 14:30:24] INFO  | Processing 3 new email(s)
[2026-03-17 14:30:25] INFO  | Created task: email_20260317_143025_Important_Update.md
[2026-03-17 14:30:25] INFO  | ✅ Created 1 task(s) from email(s)
```

---

## Troubleshooting

### Connection Failed

**Error**: `IMAP login failed`

**Solution**:
- Make sure you're using an App Password, not your regular password
- Enable 2-factor authentication on your Google account
- Regenerate the App Password if needed
- Ensure IMAP is enabled in Gmail Settings → See all settings → Forwarding and POP/IMAP

### No Emails Found

**Error**: `No new emails to process`

**Solutions**:
- Check that emails exist in your INBOX folder
- Try increasing `INITIAL_LOOKBACK_HOURS`
- Check that `processed_emails.json` isn't blocking all emails (delete it to reset)

### Permission Errors

**Error**: `Cannot create task file`

**Solution**:
- Ensure `AI_Employee_Vault/Inbox` directory exists
- Check write permissions

---

## Requirements

- Python 3.8+
- Valid Gmail account
- App Password from Google Account settings
- IMAP enabled in Gmail settings

---

## Output Messages

| Message | Meaning |
|---------|---------|
| `DETECTED | New email from sender@example.com` | New email found |
| `CREATED_TASK | filename.md` | Task file created successfully |
| `SKIPPED | Already processed` | Email was already processed |
| `ERROR: <reason>` | Operation failed |

---

## Security Notes

- **Never commit** `.env` file to version control
- App Passwords are more secure than regular passwords for scripts
- Emails are read-only (never deleted or modified)
- All credentials are stored in environment variables only

---

## Example Workflow

```
1. Email arrives in Gmail
2. Gmail Watcher detects new email via IMAP
3. Email is converted to markdown task
4. Task is placed in AI_Employee_Vault/Inbox/
5. Vault Watcher detects new task file
6. AI Employee processes the task
7. Plan is created in Needs_Action/
8. Task is executed and moved to Done/
```
