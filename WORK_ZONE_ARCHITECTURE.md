# Cloud vs Local Work-Zone Architecture

**A complete separation of responsibilities between cloud VM and local machine for safe, efficient AI Employee operation**

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI Employee Work-Zone System                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────┐          ┌──────────────────────┐    │
│  │   CLOUD VM (Remote)   │          │  LOCAL MACHINE        │    │
│  │                      │          │  (Your Computer)       │    │
│  └──────────────────────┘          └──────────────────────┘    │
│              │                                │                   │
│              │                                │                   │
│         │                                    │                   │
│         ▼                                    ▼                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                   AI_Employee_Vault/                    │  │
│  │                                                          │  │
│  │  ┌─────────────────┐    ┌──────────────────────────┐   │  │
│  │  │ Needs_Action/    │───▶│ Pending_Approval/       │   │  │
│  │  │   email/         │    │   email/                │   │  │
│  │  │   social/        │    │   social/               │   │  │
│  │  └─────────────────┘    └──────────────────────────┘   │  │
│  │                                                          │  │
│  │  ┌─────────────────┐    ┌──────────────────────────┐   │  │
│  │  │   Approved/      │───▶│ In_Progress/            │   │  │
│  │  └─────────────────┘    │   cloud/    local/       │   │  │
│  │                          └──────────────────────────┘   │  │
│  │                                                          │  │
│  │  ┌─────────────────┐                                     │  │
│  │  │   Done/          │ ◀─── Tasks completed              │  │
│  │  └─────────────────┘                                     │  │
│  └────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Responsibilities

### 🔷 CLOUD VM RESPONSIBILITIES

| Task | Description | Example |
|------|-------------|---------|
| **Email Triage** | Sort and categorize incoming emails | Categorize by urgency, customer, topic |
| **Draft Email Replies** | Create response drafts (NOT send) | Draft replies to customer inquiries |
| **Draft Social Posts** | Create post content (NOT post) | Draft LinkedIn/Twitter/Facebook posts |
| **Generate Approvals** | Create approval requests only | Send tasks to Pending_Approval |
| **Analysis** | Analyze tasks and create plans | Break down complex tasks |

### 💻 LOCAL MACHINE RESPONSIBILITIES

| Task | Description | Example |
|------|-------------|---------|
| **Review Drafts** | Review cloud-generated drafts | Check email drafts for accuracy |
| **Approve Tasks** | Make approval decisions | Move tasks to Approved/ |
| **Send Emails** | Final email sending | Actually send emails via SMTP |
| **Post Social Media** | Final posting | Post to LinkedIn, Twitter, etc. |
| **WhatsApp Sessions** | Handle WhatsApp | WhatsApp automation/sessions |
| **Payment Actions** | Execute payments | Process invoices, payments |
| **Update Dashboard** | Update Dashboard.md | Primary writer of system status |

---

## Folder Structure

```
AI_Employee_Vault/
│
├── Needs_Action/                    # NEW tasks arrive here
│   ├── email/                        # Email-related tasks
│   │   └── customer_inquiry.md
│   └── social/                       # Social media tasks
│       └── linkedin_post_announcement.md
│
├── Pending_Approval/                # Cloud moves drafts here
│   ├── email/                        # Email drafts awaiting approval
│   │   ├── approval_email_20260326_120000.md
│   │   └── approval_email_20260326_121500.md
│   └── social/                       # Social drafts awaiting approval
│       ├── approval_social_20260326_120000.md
│       └── approval_social_20260326_121500.md
│
├── Approved/                        # Local moves approved tasks here
│   ├── approval_email_20260326_120000.md
│   └── approval_social_20260326_120000.md
│
├── In_Progress/                     # Tasks currently being processed
│   ├── cloud/                        # Tasks being processed by cloud
│   │   └── task_name.md
│   └── local/                        # Tasks being processed by local
│       └── task_name.md
│
├── Done/                            # Completed tasks
│   ├── completed_email_task.md
│   └── completed_social_task.md
│
└── Errors/                          # Failed tasks
    └── failed_task_error_20260326_130000.md
```

---

## Processing Logic

### 1. CLOUD PROCESSING (Automatic)

```
┌──────────────────────┐
│  Needs_Task Arrives   │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Cloud Processor      │
│  - Analyzes task       │
│  - Creates draft       │
│  - Moves to           │
│    Pending_Approval  │
└──────────────────────┘
           │
           ▼
┌──────────────────────┐
│  Pending_Approval/    │
│  (Awaiting Local)     │
└──────────────────────┘
```

### 2. LOCAL PROCESSING (Manual/Triggered)

```
┌──────────────────────┐
│  User Reviews Tasks   │
│  in Pending_Approval  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Move to Approved/    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Local Processor      │
│  - Claims task        │
│  - Executes action    │
│    (send/post/pay)    │
│  - Updates Dashboard  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Move to Done/        │
└──────────────────────┘
```

---

## Claim-by-Move Rule

**A task is considered "claimed" when moved to an In_Progress folder.**

```
Task Approval Flow:

cloud draft → Pending_Approval/email/approval_*.md
                                     │
                                     ▼ (user approves)
                              Approved/approval_*.md
                                     │
                                     ▼ (local claims)
                    In_Progress/local/approval_*.md (CLAIMED!)
                                     │
                                     ▼ (execution completes)
                              Done/approval_*.md
```

**Benefits:**
- ✅ Prevents duplicate processing
- ✅ Clear ownership indication
- ✅ Easy to see what's being worked on
- ✅ Automatic conflict prevention

---

## Single-Writer Rule (Dashboard.md)

```
┌─────────────────────────────────────────────────────────────┐
│                DASHBOARD.md                             │
│                (Status Document)                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  📋 PRIMARY WRITER: LOCAL MACHINE                           │
│                                                             │
│  - Local system has SOLE ownership of Dashboard.md         │
│  - Cloud system does NOT write to Dashboard.md            │
│  - Only updates via controlled, non-conflicting methods    │
│                                                             │
│  📊 Cloud can:                                             │
│  - Write to separate cloud logs                            │
│  - Append to logs (read-only for Dashboard)                │
│  - Never directly modify Dashboard.md                       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Implementation:**

Cloud:
```python
# Cloud NEVER writes to Dashboard.md
# Instead, cloud writes to:
logs/cloud_dashboard.log
```

Local:
```python
# Local can safely update Dashboard.md
# Dashboard.md is single-writer (local only)
```

---

## Complete Workflow Example

### Scenario: Customer Email Inquiry

#### Step 1: Email Arrives (Cloud)

```
Incoming Email → Gmail Watcher → Needs_Action/email/customer_inquiry.md
```

**File:** `Needs_Action/email/customer_inquiry.md`
```markdown
# Customer Inquiry

## From
john@example.com

## Subject
Question about AI Employee features

## Message
Hi, I'm interested in learning more about your AI Employee system.
Can you provide more details?
```

#### Step 2: Cloud Creates Draft (Automatic)

```
Cloud Processor → Analyzes → Creates draft → Moves to Pending_Approval
```

**File:** `Pending_Approval/email/approval_email_20260326_120000.md`
```markdown
# Approval Request - EMAIL

**Generated:** 2026-03-26 12:00:00
**Generated By:** Cloud Work-Zone
**Task File:** customer_inquiry.md
**Task Type:** email

---

## Draft Content

# Email Draft - Cloud Generated

**Generated:** 2026-03-26 12:00:00
**To:** john@example.com
**Subject:** Re: Question about AI Employee features

---

## Draft Reply

Dear John,

Thank you for your interest in our AI Employee system!

Our AI Employee is a comprehensive autonomous system that includes:

1. **Bronze Tier** - Foundation: Obsidian vault, file watching, basic automation
2. **Silver Tier** - Integration: Gmail, LinkedIn, MCP servers, scheduling
3. **Gold Tier** - Intelligence: Cross-domain, Odoo accounting, social APIs, autonomous chaining
4. **Platinum Tier** - Deployment: 24/7 cloud operation with PM2

Each tier builds upon the previous one, creating a fully autonomous digital employee.

Would you like me to schedule a demo call to discuss your specific use case?

Best regards,
AI Employee Team

---

## Cloud Notes
This is a draft email generated by the cloud AI Employee.
It has NOT been sent yet. Review and approve before final sending.
```

#### Step 3: Local Review & Approval (Manual)

```
User (You) reviews draft → Approves → Moves to Approved/
```

**Action:**
```bash
# User reviews the draft
cat Pending_Approval/email/approval_email_20260326_120000.md

# User approves (moves to Approved/)
mv Pending_Approval/email/approval_email_20260326_120000.md Approved/
```

#### Step 4: Local Execution (Automatic/Manual)

```
Local Processor → Claims task → Sends email → Moves to Done/
```

**Process:**
1. Local processor scans Approved/
2. Finds approval_*.md
3. Moves to In_Progress/local/ (CLAIMED)
4. Extracts draft content
5. Sends via Gmail SMTP
6. Updates Dashboard.md
7. Moves to Done/

**Result:**
```
Done/customer_inquiry.md
```

---

## Example 2: LinkedIn Post

### Cloud Processing

```
Needs_Action/social/linkedin_post.md
    ↓
Cloud Processor creates draft
    ↓
Pending_Approval/social/approval_social_*.md
```

### Local Processing

```
Approved/approval_social_*.md
    ↓
In_Progress/local/approval_social_*.md (CLAIMED)
    ↓
Local posts to LinkedIn
    ↓
Done/linkedin_post.md
```

---

## Task State Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                       TASK LIFECYCLE                           │
└─────────────────────────────────────────────────────────────────┘

 NEW → INBOX → NEEDS_ACTION → [Cloud Processing]
                                                    │
                                                    ▼
                                          PENDING_APPROVAL
                                                    │
                                ┌───────────────┴───────────────┐
                                │                           │
                         [User Review]              [Auto-approve?]
                                │                           │
                                ▼                           ▼
                            APPROVED                     APPROVED
                                │                           │
                                ▼                           ▼
                          CLAIMED (In_Progress/local)
                                │
                                ▼
                           EXECUTE ACTION
                    (send/post/payment/whatsapp)
                                │
                                ▼
                              DONE
```

---

## File Naming Conventions

### Draft Files (Cloud Created)
```
approval_{type}_{timestamp}.md

Examples:
- approval_email_20260326_120000.md
- approval_social_20260326_121500.md
- approval_payment_20260326_130000.md
```

### In-Progress Files (Claimed)
```
{original_task_name}.md

The same filename moves to In_Progress/local/
```

---

## Scheduling

### Cloud VM Schedule (Cron)
```bash
# Process Needs_Action every 2 minutes
*/2 * * * * cd /home/ubuntu/AI_Employee && python3 scripts/cloud_processor.py --scan >> logs/cloud_processor.log 2>&1
```

### Local Schedule (Manual/Triggered)
```bash
# Run when you want to process approved tasks
./local_processor.sh --scan

# Or check status
./local_processor.sh --status
```

---

## Benefits

### ✅ Safety
- Sensitive actions (send/post/pay) only on local machine
- Cloud cannot accidentally send/post/pay
- Full control over final actions

### ✅ Efficiency
- Cloud handles 24/7 processing (triage, drafts)
- Local handles quick approvals and execution
- No duplicate processing

### ✅ Control
- You decide what gets sent/posted/paid
- Review all drafts before execution
- Claim-by-move prevents conflicts

### ✅ Transparency
- Clear folder structure shows task state
- Audit trail in logs
- Dashboard shows system status

---

## Scripts Summary

| Script | Runs On | Purpose |
|--------|---------|---------|
| `cloud_processor.py` | Cloud VM | Process Needs_Action → create drafts |
| `local_processor.py` | Local | Process Approved → execute actions |
| `sync.sh` | Both | Sync vault changes via Git |

---

## Quick Start

### Cloud VM Setup
```bash
# Add to crontab
crontab -e

# Add this line:
*/2 * * * * cd /home/ubuntu/AI_Employee && python3 scripts/cloud_processor.py --scan >> logs/cloud_processor.log 2>&1
```

### Local Machine Setup
```bash
# Process approved tasks
python scripts/local_processor.py --scan

# Or check status
python scripts/local_processor.py --status
```

---

## Conflict Prevention

1. **File-based locks** - .sync.lock prevents concurrent sync
2. **Claim-by-move** - Only one system owns a task at a time
3. **Separate folders** - Cloud and local work in different zones
4. **Single-writer rule** - Only local updates Dashboard.md
5. **Clear naming** - approval_* files indicate pending state
