#!/usr/bin/env python3
"""
CEO Briefing - Generate weekly executive reports.

Usage:
    python scripts/ceo_briefing.py

Generates: AI_Employee_Vault/Reports/CEO_weekly.md
"""

import os
import sys
import re
from datetime import datetime
from pathlib import Path

# Load environment variables
ENV_FILE = Path(__file__).parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent
REPORT_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Reports" / "CEO_weekly.md"
DONE_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Done"
APPROVAL_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Needs_Approval"
ACCOUNTING_FILE = PROJECT_ROOT / "AI_Employee_Vault" / "Accounting" / "Current_Month.md"
ACTIONS_LOG = PROJECT_ROOT / "logs" / "actions.log"
BUSINESS_LOG = PROJECT_ROOT / "AI_Employee_Vault" / "Logs" / "business.log"

# Key folders to check for health
KEY_FOLDERS = [
    PROJECT_ROOT / "AI_Employee_Vault" / "Inbox",
    PROJECT_ROOT / "AI_Employee_Vault" / "Needs_Action",
    PROJECT_ROOT / "AI_Employee_Vault" / "Done",
    PROJECT_ROOT / "AI_Employee_Vault" / "Accounting",
    PROJECT_ROOT / "AI_Employee_Vault" / "Logs",
    PROJECT_ROOT / "logs"
]
# =======================================


def count_completed_tasks():
    """Count completed tasks from Done directory."""
    try:
        if DONE_DIR.exists():
            tasks = list(DONE_DIR.glob("*.md"))
            return len(tasks)
        return 0
    except Exception:
        return 0


def count_from_log(log_pattern):
    """Count occurrences in actions log."""
    try:
        if not ACTIONS_LOG.exists():
            return None

        content = ACTIONS_LOG.read_text(encoding='utf-8')
        matches = re.findall(log_pattern, content)
        return len(matches)
    except Exception:
        return None


def count_pending_approvals():
    """Count pending approvals from Needs_Approval directory."""
    try:
        if APPROVAL_DIR.exists():
            approvals = list(APPROVAL_DIR.glob("*.md"))
            # Filter out completed ones
            pending = [f for f in approvals if not f.suffix in ['.approved', '.rejected', '.timeout']]
            return len(pending)
        return 0
    except Exception:
        return 0


def get_financial_summary():
    """Get financial summary from accounting file."""
    try:
        if not ACCOUNTING_FILE.exists():
            return None

        content = ACCOUNTING_FILE.read_text(encoding='utf-8')

        # Parse amounts from table
        income = 0.0
        expense = 0.0

        for line in content.split('\n'):
            if line.startswith('|') and not line.startswith('|--') and not line.startswith('| Date'):
                parts = line.split('|')
                if len(parts) >= 4:
                    transaction_type = parts[2].strip().lower()
                    amount_str = parts[3].strip()
                    try:
                        amount = float(amount_str.replace('$', '').replace(',', ''))
                        if transaction_type == 'income':
                            income += amount
                        elif transaction_type == 'expense':
                            expense += amount
                    except ValueError:
                        continue

        return {
            'income': income,
            'expense': expense,
            'balance': income - expense
        }
    except Exception:
        return None


def check_system_health():
    """Check overall system health."""
    health = {
        'folders': True,
        'logs': True,
        'status': 'OK'
    }

    # Check key folders
    missing_folders = []
    for folder in KEY_FOLDERS:
        if not folder.exists():
            missing_folders.append(str(folder.name))
            health['folders'] = False

    # Check log activity (last 7 days)
    log_activity = False
    if ACTIONS_LOG.exists():
        try:
            # Simple check - if log has content in last 1000 chars
            content = ACTIONS_LOG.read_text(encoding='utf-8')[-1000:]
            if content.strip():
                log_activity = True
        except:
            pass

    if BUSINESS_LOG.exists():
        try:
            content = BUSINESS_LOG.read_text(encoding='utf-8')[-1000:]
            if content.strip():
                log_activity = True
        except:
            pass

    health['logs'] = log_activity

    # Determine overall status
    if missing_folders or not log_activity:
        health['status'] = 'WARNING'

    return health, missing_folders


def generate_report():
    """Generate the CEO weekly report."""
    # Gather data
    completed_tasks = count_completed_tasks()
    emails_sent = count_from_log(r'EMAIL_SENT')
    linkedin_posts = count_from_log(r'LINKEDIN_POST|POST_SUCCESS')
    pending_approvals = count_pending_approvals()
    financials = get_financial_summary()
    health, missing_folders = check_system_health()

    # Build report
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report_date = datetime.now().strftime("%B %d, %Y")

    report = f"""# CEO Weekly Briefing

**Generated:** {timestamp}
**Report Date:** Week of {report_date}

---

## Executive Summary

### 📊 Key Metrics

| Metric | Count |
|--------|-------|
| Tasks Completed | {completed_tasks} |
| Emails Sent | {emails_sent if emails_sent is not None else 'N/A'} |
| LinkedIn Posts | {linkedin_posts if linkedin_posts is not None else 'N/A'} |
| Pending Approvals | {pending_approvals} |

---

## 💰 Financial Summary

"""

    if financials:
        report += f"""| Category | Amount |
|----------|--------|
| Total Income | ${financials['income']:,.2f} |
| Total Expense | ${financials['expense']:,.2f} |
| **Net Balance** | **${financials['balance']:,.2f}** |

"""
    else:
        report += "*Financial data unavailable*\n\n"

    report += "---\n\n## 🏥 System Health\n\n"

    if health['status'] == 'OK':
        report += "**Status:** ✅ OK\n\n"
        report += "- All key folders present\n"
        report += "- Log activity detected\n"
        report += "- Systems operational\n"
    else:
        report += "**Status:** ⚠️ WARNING\n\n"
        report += "- Some issues detected:\n"
        if missing_folders:
            for folder in missing_folders:
                report += f"  - Missing folder: {folder}\n"
        if not health['logs']:
            report += "  - No recent log activity\n"

    report += "\n---\n\n## 📝 Details\n\n"

    report += f"""### Tasks Completed
{completed_tasks} tasks moved to Done folder this week.

### Communications
- **Emails Sent:** {emails_sent if emails_sent is not None else 'Data unavailable'}
- **LinkedIn Posts:** {linkedin_posts if linkedin_posts is not None else 'Data unavailable'}

### Approvals
{pending_approvals} items awaiting human approval.

---

## 📈 Notes

- This report is automatically generated weekly
- Previous report is overwritten
- For detailed logs, check: `logs/` and `AI_Employee_Vault/Logs/`

---

*End of Report - {timestamp}*
"""

    # Ensure Reports directory exists
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Write report
    try:
        REPORT_PATH.write_text(report, encoding='utf-8')
        print("REPORT_GENERATED")
        return True
    except Exception as e:
        print(f"ERROR: Failed to write report - {e}")
        return False


def main():
    """Main entry point."""
    success = generate_report()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
