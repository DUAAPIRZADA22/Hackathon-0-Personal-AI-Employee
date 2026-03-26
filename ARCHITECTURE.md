# AI Employee - Architecture Documentation

## System Overview

The AI Employee is a multi-tier autonomous agent system that combines file-system watching, task planning, MCP (Model Context Protocol) servers, and human-in-the-loop workflows to create a fully functional digital employee.

### Three-Tier Architecture

```
                    ┌─────────────────────────────────────┐
                    │          GOLD TIER                   │
                    │  • Full cross-domain integration     │
                    │  • Odoo accounting + social APIs     │
                    │  • Ralph Wiggum autonomous chaining  │
                    │  • CEO Briefing + Audit logging      │
                    └─────────────────┬───────────────────┘
                                      │
                    ┌─────────────────┴───────────────────┐
                    │         SILVER TIER                  │
                    │  • Email automation (Gmail SMTP)     │
                    │  • LinkedIn content generation       │
                    │  • Task planner with priority        │
                    │  • MCP server for external actions   │
                    │  • Human approval workflow           │
                    └─────────────────┬───────────────────┘
                                      │
                    ┌─────────────────┴───────────────────┐
                    │         BRONZE TIER                  │
                    │  • Obsidian vault structure          │
                    │  • File system watcher (Inbox)       │
                    │  • File triage skill                │
                    │  • Basic logging                    │
                    └─────────────────────────────────────┘
```

---

## Component Architecture

### 1. Core Components

#### Vault Watcher (`scripts/watch_inbox.py`)
- **Purpose**: Monitors `AI_Employee_Vault/Inbox` for new task files
- **Technology**: `watchdog` for file system events
- **Features**:
  - SHA256 duplicate detection
  - Persistent database (`logs/processed_files.json`)
  - Configurable polling interval

#### Task Planner (`scripts/task_planner.py`)
- **Purpose**: Converts raw tasks into actionable plans
- **Output**: `Plan_YYYYMMDD_HHMMSS.md` files in `Needs_Action/`
- **Features**:
  - Priority detection (High/Medium/Low)
  - Approval requirement detection
  - Checkbox-based task breakdown

#### Error Recovery (`scripts/error_recovery.py`)
- **Purpose**: Graceful error handling with retry logic
- **Workflow**:
  1. Log error to `logs/errors.log`
  2. Move task to `Errors/` folder
  3. Wait 5 minutes
  4. Retry task execution
  5. Create approval request for critical failures

#### Log Watcher (`scripts/log_watcher.py`)
- **Purpose**: Autonomous log monitoring
- **Pattern Classification**:
  - INFO: Normal operations
  - WARNING: Potential issues (triggers retry)
  - CRITICAL: System failures (triggers approval)

#### Ralph Wiggum Loop (`scripts/ralph_wiggum_loop.py`)
- **Purpose**: Autonomous multi-step task chaining
- **Features**:
  - Detects task type from content
  - Generates follow-up tasks automatically
  - Patterns for social media, email, accounting

---

### 2. MCP Server Architecture

The system uses 9 specialized MCP servers for domain-specific operations:

```
┌─────────────────────────────────────────────────────────────────┐
│                         Claude / LLM                             │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ MCP Protocol (stdio)
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
┌───────▼────────┐  ┌───────▼────────┐  ┌───────▼────────┐
│  business-mcp  │  │   email-mcp    │  │   social-mcp   │
│  (send_email)  │  │  (send_email)  │  │ (generate_post)│
│  (post_social) │  │                │  │ (save_post)    │
└────────────────┘  └────────────────┘  └────────────────┘
        │                    │                    │
┌───────▼────────┐  ┌───────▼────────┐  ┌───────▼────────┐
│ accounting-mcp │  │  approval-mcp  │  │    audit-mcp   │
│  (add_entry)   │  │(request_apprv) │  │  (log_audit)   │
│  (get_totals)  │  │(check_status)  │  │(get_summary)   │
└────────────────┘  └────────────────┘  └────────────────┘
        │                    │                    │
┌───────▼────────┐  ┌───────▼────────┐  ┌───────▼────────┐
│    vault-mcp   │  │    odoo-mcp    │  │  facebook-mcp  │
│  (move_file)   │  │(create_invoice)│  │(post_facebook)│
│ (list_folder)  │  │(get_balance)   │  │(get_insights)  │
└────────────────┘  └────────────────┘  └────────────────┘
                             │
                    ┌───────▼────────┐
                    │  twitter-mcp   │
                    │  (post_tweet)  │
                    │(get_metrics)   │
                    └────────────────┘
                             │
                    ┌───────▼────────┐
                    │ instagram-mcp  │
                    │(get_media)     │
                    │(get_insights)  │
                    └────────────────┘
```

#### MCP Server Details

| Server | Tools | External APIs |
|--------|-------|---------------|
| `business-mcp` | send_email, post_linkedin, log_activity | Gmail SMTP |
| `email-mcp` | send_email | Gmail SMTP |
| `social-mcp` | generate_post, save_post, get_activity_summary | None |
| `accounting-mcp` | add_entry, get_totals | None |
| `vault-mcp` | move_file, list_folder, create_task | File system |
| `approval-mcp` | request_approval, check_status, list_pending | File system |
| `audit-mcp` | log_audit, get_summary, search_logs | File system |
| `odoo-mcp` | create_invoice, create_expense, get_balance | Odoo JSON-RPC |
| `facebook-mcp` | post_facebook, get_insights | Facebook Graph API |
| `twitter-mcp` | post_tweet, get_metrics, get_activity_summary | Twitter API v2 |
| `instagram-mcp` | get_media, get_insights, create_container | Instagram Graph API |

---

### 3. Data Flow

```
User Creates Task
       │
       ▼
┌──────────────┐
│ Inbox/       │ ← watch_inbox.py monitoring
│ task.md      │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ SHA256 Check │ → Duplicate? → Skip
└──────┬───────┘
       │ No
       ▼
┌──────────────┐
│ task_planner │
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│ Needs_Action/    │
│ Plan_*.md        │
└──────┬───────────┘
       │
       ▼
┌──────────────┐     ┌──────────────┐
│ Human Review │ →   │ Auto-Execute │
│ (optional)   │     │ (MCP)        │
└──────┬───────┘     └──────┬───────┘
       │                     │
       ▼                     ▼
┌──────────────┐     ┌──────────────┐
│ Approval     │     │ Execution    │
│ Required?    │     │ Log          │
└──────┬───────┘     └──────┬───────┘
       │ Yes                │
       ▼                    ▼
┌──────────────┐     ┌──────────────┐
│ Needs_Approval│    │ Done/        │
│ approval_*.md│    │ task.md      │
└──────────────┘     └──────┬───────┘
                            │
                            ▼
                     ┌──────────────┐
                     │ Ralph Wiggum │
                     │ Loop         │
                     └──────┬───────┘
                            │
                            ▼
                     ┌──────────────┐
                     │ New Followup │
                     │ Tasks        │
                     └──────────────┘
```

---

### 4. File Structure

```
bronze-tier/
├── AI_Employee_Vault/
│   ├── Inbox/              # Raw input tasks
│   ├── Needs_Action/       # Generated plans
│   ├── Needs_Approval/     # Human approval requests
│   ├── Done/               # Completed tasks
│   ├── Errors/             # Failed tasks with retry
│   ├── Accounting/         # Financial tracking
│   │   └── Current_Month.md
│   ├── Social/             # Generated social content
│   ├── Logs/               # Activity logs
│   └── Reports/            # CEO Briefings
│
├── scripts/
│   ├── watch_inbox.py      # File system watcher
│   ├── task_planner.py     # Task planning engine
│   ├── send_email.py       # Gmail SMTP client
│   ├── run_ai_employee.py  # Main scheduler
│   ├── error_recovery.py   # Error handler
│   ├── log_watcher.py      # Log monitoring
│   ├── accounting_manager.py
│   ├── ceo_briefing.py     # Weekly reports
│   └── ralph_wiggum_loop.py # Autonomous chaining
│
├── mcp-servers/
│   ├── business-mcp/
│   ├── email-mcp/
│   ├── social-mcp/
│   ├── accounting-mcp/
│   ├── vault-mcp/
│   ├── approval-mcp/
│   ├── audit-mcp/
│   ├── odoo-mcp/
│   ├── facebook-mcp/
│   ├── twitter-mcp/
│   └── instagram-mcp/
│
├── .claude/skills/         # Agent skill definitions
├── vault/                  # Documentation vault
├── logs/                   # System logs
├── .env                    # Credentials (gitignored)
├── .env.example            # Credential template
└── ARCHITECTURE.md         # This file
```

---

### 5. External Integrations

#### Email (Gmail SMTP)
- **Host**: `smtp.gmail.com:587`
- **Auth**: App Password (2FA required)
- **TLS**: Required

#### Odoo Community
- **Protocol**: XML-RPC
- **Endpoints**: `/xmlrpc/2/common`, `/xmlrpc/2/object`
- **Port**: 8069 (default)

#### Facebook/Instagram
- **API**: Graph API v21.0
- **Auth**: Page Access Token / User Access Token
- **Permissions**: `pages_manage_posts`, `instagram_basic`

#### Twitter/X
- **API**: Twitter API v2
- **Auth**: Bearer Token
- **Endpoint**: `https://api.twitter.com/2/tweets`

---

### 6. Configuration

### Environment Variables

```bash
# Email
EMAIL_ADDRESS=your@gmail.com
EMAIL_PASSWORD=your_app_password

# LinkedIn
LINKEDIN_EMAIL=your@email.com
LINKEDIN_PASSWORD=your_password

# Social Media APIs
TWITTER_BEARER_TOKEN=your_token
FACEBOOK_APP_ID=your_id
FACEBOOK_APP_SECRET=your_secret
FACEBOOK_PAGE_TOKEN=your_token
INSTAGRAM_USER_ID=your_id
INSTAGRAM_ACCESS_TOKEN=your_token

# Odoo
ODOO_URL=http://localhost:8069
ODOO_DB=odoo
ODOO_USERNAME=admin
ODOO_PASSWORD=your_password
```

---

### 7. Deployment

#### Local Development
```bash
# Install dependencies
pip install watchdog requests mcp

# Set up environment
cp .env.example .env
# Edit .env with your credentials

# Run the AI Employee
python scripts/run_ai_employee.py --daemon
```

#### Production (Windows Task Scheduler)
```xml
<!-- Task Scheduler XML -->
<Task>
  <Triggers>
    <BootTrigger />
  </Triggers>
  <Actions>
    <Exec>
      <Command>python</Command>
      <Arguments>scripts\run_ai_employee.py --daemon</Arguments>
    </Exec>
  </Actions>
</Task>
```

#### Production (Linux cron)
```cron
@reboot cd /path/to/bronze-tier && python scripts/run_ai_employee.py --daemon
```

---

### 8. Security Considerations

1. **Credential Management**
   - Never commit `.env` to version control
   - Use `.env.example` as template
   - Rotate credentials periodically

2. **API Rate Limits**
   - Twitter: 300 tweets per 3 hours
   - Facebook: 200 calls per hour
   - Gmail: 500 emails per day

3. **File Access**
   - Lock file prevents duplicate execution
   - SHA256 prevents duplicate processing
   - Error isolation in `Errors/` folder

4. **Human-in-the-Loop**
   - Critical actions require approval
   - Approval files stored in `Needs_Approval/`
   - Status changes manually reviewed

---

### 9. Troubleshooting

#### Common Issues

| Issue | Solution |
|-------|----------|
| Unicode encoding errors | Ensure UTF-8 encoding on all file operations |
| Gmail auth failed | Generate App Password with 2FA enabled |
| LinkedIn timeout | Use content generator or API instead |
| MCP server not found | Check server path in Claude config |
| Duplicate tasks | Check `logs/processed_files.json` |

#### Log Files

- `logs/ai_employee.log` - Main system log
- `logs/errors.log` - Error tracking
- `logs/actions.log` - MCP action tracking
- `logs/ralph_wiggum.log` - Task chaining activity
- `logs/facebook.log` - Facebook API calls
- `logs/audit.log` - Audit trail

---

### 10. Extension Guide

#### Adding a New MCP Server

1. Create directory: `mcp-servers/your-server/`
2. Create `server.py` with:
   - `@server.list_tools()` decorator
   - `@server.call_tool()` decorator
   - stdio_server in `async def main()`
3. Add to `.env.example` if credentials needed
4. Update this architecture document

#### Adding Chain Patterns

Edit `scripts/ralph_wiggum_loop.py`:

```python
CHAIN_PATTERNS = {
    "your_task_type": [
        {"action": "followup_action", "delay_hours": 24, "description": "..."}
    ]
}
```

---

### 11. License

MIT License - See LICENSE file for details

### 12. Contributing

Contributions welcome! Please read CONTRIBUTING.md for guidelines.
