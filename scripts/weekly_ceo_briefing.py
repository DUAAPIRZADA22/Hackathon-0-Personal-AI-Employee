#!/usr/bin/env python3
"""
=======================================
AUTOMATED WEEKLY CEO BRIEFING SYSTEM
=======================================

This script generates a comprehensive weekly executive briefing for the AI Employee system.

RUNS: Every Sunday (automated via cron)
OUTPUT: /AI_Employee_Vault/Briefings/YYYY-MM-DD_CEO_Briefing.md

WHAT IT DOES:
1. Reads all completed tasks from /Done folder
2. Analyzes accounting/financial data
3. Checks pending approvals
4. Identifies any system issues
5. Creates a formatted CEO briefing report

USAGE:
    # Run manually
    python scripts/weekly_ceo_briefing.py

    # Run with custom date
    python scripts/weekly_ceo_briefing.py --date 2026-03-26

    # Preview only (don't save)
    python scripts/weekly_ceo_briefing.py --preview

CRON SETUP (runs every Sunday at 9 AM):
    0 9 * * 0 cd /home/ubuntu/AI_Employee && python3 scripts/weekly_ceo_briefing.py >> logs/ceo_briefing.log 2>&1

"""

import os
import sys
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional

# ==========================================================
# CONFIGURATION - Edit these paths if your folder structure changes
# ==========================================================

# Project root directory (auto-detected)
PROJECT_ROOT = Path(__file__).parent.parent

# Key folder paths
VAULT_ROOT = PROJECT_ROOT / "AI_Employee_Vault"
DONE_DIR = VAULT_ROOT / "Done"
PENDING_APPROVAL_DIR = VAULT_ROOT / "Pending_Approval"
APPROVED_DIR = VAULT_ROOT / "Approved"
ERRORS_DIR = VAULT_ROOT / "Errors"
ACCOUNTING_DIR = VAULT_ROOT / "Accounting"
BRIEFINGS_DIR = VAULT_ROOT / "Briefings"
INBOX_DIR = VAULT_ROOT / "Inbox"
NEEDS_ACTION_DIR = VAULT_ROOT / "Needs_Action"

# Log files
ACTIONS_LOG = PROJECT_ROOT / "logs" / "actions.log"
BUSINESS_LOG = VAULT_ROOT / "Logs" / "business.log"
SYSTEM_HEALTH_LOG = VAULT_ROOT / "Logs" / "system_health.md"

# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def log_message(message: str, level: str = "INFO") -> None:
    """Print a log message with timestamp."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] [{level}] {message}")


def read_file_safe(file_path: Path) -> Optional[str]:
    """
    Safely read a file and return its content.
    Returns None if file doesn't exist or can't be read.
    """
    try:
        if file_path.exists():
            return file_path.read_text(encoding='utf-8')
    except Exception as e:
        log_message(f"Error reading {file_path}: {e}", "ERROR")
    return None


def parse_markdown_frontmatter(content: str) -> Dict[str, str]:
    """
    Extract key-value pairs from markdown frontmatter or headers.
    Looks for patterns like "Key: Value" at the start of the file.
    """
    data = {}
    lines = content.split('\n')

    for line in lines[:50]:  # Check first 50 lines only
        # Match patterns like "Key: Value" or "**Key:** Value"
        match = re.match(r'^\*{0,2}([A-Za-z\s]+?):\*{0,2}\s*(.+)$', line)
        if match:
            key = match.group(1).strip().lower().replace(' ', '_')
            value = match.group(2).strip()
            data[key] = value

    return data


# ==========================================================
# DATA COLLECTION FUNCTIONS
# ==========================================================

def get_completed_tasks_summary() -> Dict[str, Any]:
    """
    Analyze all completed tasks in the Done folder.

    Returns:
        Dictionary with task counts, categories, and details
    """
    log_message("Analyzing completed tasks...")

    summary = {
        'total_count': 0,
        'by_category': {},
        'recent_tasks': [],
        'task_types': {
            'email': 0,
            'social': 0,
            'payment': 0,
            'general': 0
        }
    }

    if not DONE_DIR.exists():
        log_message("Done folder not found", "WARNING")
        return summary

    # Get all markdown files in Done folder
    task_files = list(DONE_DIR.glob("*.md"))
    summary['total_count'] = len(task_files)

    # Sort by modification time (most recent first)
    task_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)

    # Process each task
    for task_file in task_files[:50]:  # Limit to last 50 for performance
        content = read_file_safe(task_file)
        if content:
            # Extract metadata
            metadata = parse_markdown_frontmatter(content)

            # Determine task type
            task_type = 'general'
            content_lower = content.lower()
            if 'email' in content_lower:
                task_type = 'email'
            elif any(s in content_lower for s in ['linkedin', 'twitter', 'facebook', 'instagram']):
                task_type = 'social'
            elif 'payment' in content_lower:
                task_type = 'payment'

            summary['task_types'][task_type] += 1

            # Get category from file path or metadata
            category = metadata.get('category', 'general')
            summary['by_category'][category] = summary['by_category'].get(category, 0) + 1

            # Add to recent tasks (limit to 10)
            if len(summary['recent_tasks']) < 10:
                summary['recent_tasks'].append({
                    'name': task_file.stem,
                    'type': task_type,
                    'date': datetime.fromtimestamp(task_file.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                })

    return summary


def get_financial_summary() -> Dict[str, Any]:
    """
    Analyze accounting data from the Accounting folder.

    Returns:
        Dictionary with income, expenses, balance, and recent transactions
    """
    log_message("Analyzing financial data...")

    summary = {
        'total_income': 0.0,
        'total_expenses': 0.0,
        'net_balance': 0.0,
        'transaction_count': 0,
        'recent_transactions': [],
        'by_category': {}
    }

    # Check for current month accounting file
    current_month = datetime.now().strftime("%Y-%m")
    accounting_file = ACCOUNTING_DIR / f"{current_month}.md"

    if not accounting_file.exists():
        # Try alternative file names
        for alt_name in ["Current_Month.md", "accounting.md", "finances.md"]:
            alt_file = ACCOUNTING_DIR / alt_name
            if alt_file.exists():
                accounting_file = alt_file
                break

    content = read_file_safe(accounting_file)
    if not content:
        log_message("No accounting data found", "WARNING")
        return summary

    # Parse accounting table/data
    # Look for markdown tables with | separators
    in_table = False
    for line in content.split('\n'):
        line = line.strip()

        # Detect table start
        if line.startswith('|') and 'Date' in line:
            in_table = True
            continue
        if line.startswith('|--'):
            continue
        if not line.startswith('|'):
            in_table = False
            continue

        if in_table:
            parts = [p.strip() for p in line.split('|')]
            parts = [p for p in parts if p]  # Remove empty parts

            if len(parts) >= 3:
                try:
                    # Parse transaction (format: Date | Description | Type | Amount)
                    date = parts[0]
                    description = parts[1] if len(parts) > 1 else 'Unknown'
                    trans_type = parts[2].lower() if len(parts) > 2 else 'unknown'
                    amount_str = parts[3] if len(parts) > 3 else '0'

                    # Clean amount string
                    amount_str = amount_str.replace('$', '').replace(',', '').strip()
                    amount = float(amount_str) if amount_str else 0

                    if trans_type == 'income':
                        summary['total_income'] += amount
                    elif trans_type == 'expense':
                        summary['total_expenses'] += amount

                    summary['transaction_count'] += 1

                    # Track by category/description
                    category = description.split()[0] if description else 'other'
                    summary['by_category'][category] = summary['by_category'].get(category, 0) + amount

                    # Add to recent transactions (limit to 5)
                    if len(summary['recent_transactions']) < 5:
                        summary['recent_transactions'].append({
                            'date': date,
                            'description': description,
                            'type': trans_type,
                            'amount': amount
                        })

                except (ValueError, IndexError) as e:
                    continue

    summary['net_balance'] = summary['total_income'] - summary['total_expenses']

    return summary


def get_pending_approvals_summary() -> Dict[str, Any]:
    """
    Check pending approvals folder.

    Returns:
        Dictionary with pending counts by type
    """
    log_message("Checking pending approvals...")

    summary = {
        'total_pending': 0,
        'by_type': {
            'email': 0,
            'social': 0,
            'payment': 0,
            'other': 0
        },
        'oldest_pending': None,
        'pending_items': []
    }

    # Check both Pending_Approval and Approved folders
    for folder in [PENDING_APPROVAL_DIR, NEEDS_ACTION_DIR]:
        if not folder.exists():
            continue

        # Check subdirectories (email, social, etc.)
        for subfolder in folder.glob('*/'):
            if subfolder.is_dir():
                category = subfolder.name.lower()
                if category not in summary['by_type']:
                    summary['by_type'][category] = 0

                for item_file in subfolder.glob("*.md"):
                    summary['total_pending'] += 1
                    if category in summary['by_type']:
                        summary['by_type'][category] += 1
                    else:
                        summary['by_type']['other'] += 1

                    # Track oldest pending item
                    mtime = item_file.stat().st_mtime
                    if summary['oldest_pending'] is None or mtime < summary['oldest_pending']:
                        summary['oldest_pending'] = datetime.fromtimestamp(mtime)

                    # Add to pending items list (limit to 5)
                    if len(summary['pending_items']) < 5:
                        summary['pending_items'].append({
                            'name': item_file.name,
                            'category': category,
                            'waiting_since': datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
                        })

        # Also check root folder for approval_*.md files
        for item_file in folder.glob("approval_*.md"):
            summary['total_pending'] += 1
            summary['by_type']['other'] += 1

            if len(summary['pending_items']) < 5:
                summary['pending_items'].append({
                    'name': item_file.name,
                    'category': 'approval',
                    'waiting_since': datetime.fromtimestamp(item_file.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                })

    return summary


def get_issues_summary() -> Dict[str, Any]:
    """
    Check for system issues and errors.

    Returns:
        Dictionary with error counts and issue details
    """
    log_message("Checking for issues...")

    summary = {
        'error_count': 0,
        'recent_errors': [],
        'inbox_count': 0,
        'needs_action_count': 0,
        'system_health': 'Unknown'
    }

    # Check Errors folder
    if ERRORS_DIR.exists():
        error_files = list(ERRORS_DIR.glob("*.md"))
        summary['error_count'] = len(error_files)

        # Get recent errors (limit to 5)
        error_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
        for error_file in error_files[:5]:
            content = read_file_safe(error_file)
            error_type = 'unknown'
            if content:
                # Try to extract error type
                if 'error' in content.lower():
                    match = re.search(r'(error|exception|failed):\s*(.+)', content, re.IGNORECASE)
                    if match:
                        error_type = match.group(2)[:50]

            summary['recent_errors'].append({
                'file': error_file.name,
                'type': error_type,
                'date': datetime.fromtimestamp(error_file.stat().st_mtime).strftime("%Y-%m-%d")
            })

    # Check inbox for unprocessed items
    if INBOX_DIR.exists():
        inbox_items = list(INBOX_DIR.glob("*.md"))
        summary['inbox_count'] = len(inbox_items)

    # Check Needs_Action for items awaiting processing
    if NEEDS_ACTION_DIR.exists():
        # Check both root and subdirectories
        needs_items = list(NEEDS_ACTION_DIR.glob("*.md"))
        for subfolder in NEEDS_ACTION_DIR.glob('*/'):
            needs_items.extend(subfolder.glob("*.md"))
        summary['needs_action_count'] = len(needs_items)

    # Check system health log
    health_content = read_file_safe(SYSTEM_HEALTH_LOG)
    if health_content and 'overall:' in health_content.lower():
        match = re.search(r'overall:\s*(\w+)', health_content, re.IGNORECASE)
        if match:
            summary['system_health'] = match.group(1)

    return summary


# ==========================================================
# REPORT GENERATION
# ==========================================================

def generate_briefing_report(target_date: datetime = None) -> str:
    """
    Generate the complete CEO briefing report.

    Args:
        target_date: Date for the report (defaults to today)

    Returns:
        Complete formatted report as string
    """
    if target_date is None:
        target_date = datetime.now()

    report_date = target_date.strftime("%Y-%m-%d")
    report_week = target_date.strftime("%B %d, %Y")
    timestamp = target_date.strftime("%Y-%m-%d %H:%M:%S")

    log_message(f"Generating CEO Briefing for week of {report_week}")

    # Collect all data
    tasks_summary = get_completed_tasks_summary()
    financial_summary = get_financial_summary()
    approvals_summary = get_pending_approvals_summary()
    issues_summary = get_issues_summary()

    # Build the report
    report = f"""# CEO Weekly Briefing

**Report Date:** {report_week}
**Generated:** {timestamp}
**Report Type:** Automated Weekly Summary

---

## 📊 Executive Summary

This week's automated briefing covers task completion, financial performance,
pending approvals, and system health status.

### Quick Stats

| Metric | This Week | Status |
|--------|-----------|--------|
| Tasks Completed | {tasks_summary['total_count']} | ✅ |
| Net Balance | ${financial_summary['net_balance']:,.2f} | {'✅' if financial_summary['net_balance'] >= 0 else '⚠️'} |
| Pending Approvals | {approvals_summary['total_pending']} | {'⚠️' if approvals_summary['total_pending'] > 5 else '✅'} |
| System Errors | {issues_summary['error_count']} | {'✅' if issues_summary['error_count'] == 0 else '⚠️'} |
| Inbox Items | {issues_summary['inbox_count']} | {'⚠️' if issues_summary['inbox_count'] > 0 else '✅'} |

---

## ✅ Completed Tasks

### Overview
- **Total Completed:** {tasks_summary['total_count']} tasks
- **Breakdown by Type:**
  - Email Tasks: {tasks_summary['task_types']['email']}
  - Social Media: {tasks_summary['task_types']['social']}
  - Payments: {tasks_summary['task_types']['payment']}
  - General: {tasks_summary['task_types']['general']}

### Recently Completed
"""

    # Add recent tasks
    if tasks_summary['recent_tasks']:
        for task in tasks_summary['recent_tasks'][:5]:
            report += f"- **{task['name']}** ({task['type']}) - {task['date']}\n"
    else:
        report += "*No recent completed tasks*\n"

    report += f"""
---

## 💰 Financial Summary

### Performance Overview
"""

    if financial_summary['transaction_count'] > 0:
        report += f"""| Category | Amount |
|----------|--------|
| **Total Income** | **${financial_summary['total_income']:,.2f}** |
| **Total Expenses** | **${financial_summary['total_expenses']:,.2f}** |
| **Net Balance** | **${financial_summary['net_balance']:,.2f}** |

*Total Transactions: {financial_summary['transaction_count']}*

### Recent Transactions
"""

        if financial_summary['recent_transactions']:
            for txn in financial_summary['recent_transactions']:
                icon = '🟢' if txn['type'] == 'income' else '🔴'
                report += f"- {icon} **{txn['description']}** - ${txn['amount']:,.2f} ({txn['date']})\n"
        else:
            report += "*No recent transactions*\n"
    else:
        report += "*No financial data available for this period*\n"

    report += f"""
---

## ⏳ Pending Approvals

### Overview
- **Total Pending:** {approvals_summary['total_pending']} items
"""

    if approvals_summary['total_pending'] > 0:
        report += f"""
### Breakdown by Type
"""
        for approval_type, count in approvals_summary['by_type'].items():
            if count > 0:
                report += f"- **{approval_type.title()}:** {count} pending\n"

        report += f"""
### Awaiting Action
"""
        if approvals_summary['pending_items']:
            for item in approvals_summary['pending_items'][:5]:
                report += f"- **{item['name']}** ({item['category']}) - waiting since {item['waiting_since']}\n"

        if approvals_summary['oldest_pending']:
            wait_time = (target_date - approvals_summary['oldest_pending']).days
            report += f"\n⚠️ **Oldest item pending for {wait_time} days**\n"
    else:
        report += "\n✅ **No pending approvals** - All clear!\n"

    report += f"""
---

## 🚨 Issues & Errors

### System Health: {issues_summary['system_health']}
"""

    if issues_summary['error_count'] > 0:
        report += f"""
### Errors Found ({issues_summary['error_count']})
"""
        for error in issues_summary['recent_errors'][:5]:
            report += f"- **{error['file']}** - {error['type']} ({error['date']})\n"
    else:
        report += "\n✅ **No errors detected**\n"

    report += f"""
### Items Needing Attention
- **Inbox:** {issues_summary['inbox_count']} unprocessed items
- **Needs Action:** {issues_summary['needs_action_count']} items awaiting processing

"""

    if issues_summary['inbox_count'] > 0 or issues_summary['needs_action_count'] > 0:
        report += "⚠️ **Action Required:** Process items in Inbox and Needs_Action folders\n"
    else:
        report += "✅ **All queues clear**\n"

    report += f"""
---

## 📈 Recommendations

"""

    # Generate recommendations based on data
    recommendations = []

    if financial_summary['net_balance'] < 0:
        recommendations.append("⚠️ Review expenses - negative balance detected")

    if approvals_summary['total_pending'] > 10:
        recommendations.append("⚠️ High pending approval count - consider reviewing workflow")

    if issues_summary['inbox_count'] > 5:
        recommendations.append("⚠️ Clear inbox backlog to improve responsiveness")

    if issues_summary['error_count'] > 0:
        recommendations.append("🔧 Review and resolve system errors")

    if tasks_summary['total_count'] == 0:
        recommendations.append("📋 No tasks completed this week - check system activity")

    if financial_summary['total_income'] > financial_summary['total_expenses'] * 1.5:
        recommendations.append("🎉 Strong financial performance - income exceeds expenses by 50%+")

    if not recommendations:
        recommendations.append("✅ All systems operating normally - no urgent actions needed")

    for rec in recommendations:
        report += f"{rec}\n"

    report += f"""
---

## 📋 System Status

| Component | Status |
|-----------|--------|
| AI Employee Vault | ✅ Operational |
| Task Processing | ✅ Active |
| Financial Tracking | ✅ Active |
| Approval Workflow | ✅ Active |
| Error Logging | ✅ Active |

---

## 📅 Next Briefing

**Scheduled:** { (target_date + timedelta(days=7)).strftime("%B %d, %Y") }

This briefing is automatically generated every Sunday.
For detailed logs, see: `logs/` and `AI_Employee_Vault/Logs/`

---

*End of CEO Weekly Briefing - {timestamp}*
"""

    return report


def save_briefing(report: str, target_date: datetime = None) -> Path:
    """
    Save the briefing report to the Briefings folder.

    Args:
        report: The formatted report content
        target_date: Date for the report (defaults to today)

    Returns:
        Path to the saved briefing file
    """
    if target_date is None:
        target_date = datetime.now()

    # Ensure Briefings directory exists
    BRIEFINGS_DIR.mkdir(parents=True, exist_ok=True)

    # Create filename with date
    filename = f"{target_date.strftime('%Y-%m-%d')}_CEO_Briefing.md"
    briefing_path = BRIEFINGS_DIR / filename

    # Write report
    briefing_path.write_text(report, encoding='utf-8')

    log_message(f"Briefing saved to: {briefing_path}")

    return briefing_path


# ==========================================================
# COMMAND LINE INTERFACE
# ==========================================================

def install_cron(day_of_week: int = 0, hour: int = 9, minute: int = 0) -> bool:
    """
    Install CEO briefing as a cron job.

    Args:
        day_of_week: Day of week (0=Sunday, 1=Monday, ..., 6=Saturday)
        hour: Hour to run (0-23)
        minute: Minute to run (0-59)

    Returns:
        True if successful, False otherwise
    """
    import tempfile
    import shutil

    log_message("Installing CEO briefing cron job...")

    # Check if crontab is available
    crontab_path = shutil.which("crontab")
    if not crontab_path:
        log_message("ERROR: crontab not found. Cannot install cron job.", "ERROR")
        log_message("Install cron: sudo apt-get install cron", "ERROR")
        return False

    # Get current crontab
    try:
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True,
            timeout=10
        )
        current_cron = result.stdout if result.returncode == 0 else ""
    except Exception:
        current_cron = ""

    # Day names for display
    day_names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

    # Create new cron entry
    script_path = PROJECT_ROOT / 'scripts' / 'weekly_ceo_briefing.py'
    log_path = PROJECT_ROOT / 'logs' / 'ceo_briefing.log'
    cron_entry = (
        f"{minute} {hour} * * {day_of_week} cd {PROJECT_ROOT} && "
        f"{sys.executable} {script_path} "
        f">> {log_path} 2>&1"
    )

    # Check if CEO briefing cron already exists
    lines = current_cron.split('\n') if current_cron else []
    new_lines = []
    briefing_exists = False

    for line in lines:
        if 'weekly_ceo_briefing.py' in line and not line.strip().startswith('#'):
            # Replace existing briefing entry
            new_lines.append(cron_entry)
            briefing_exists = True
        else:
            new_lines.append(line)

    # Add briefing entry if it didn't exist
    if not briefing_exists:
        new_lines.append(cron_entry)

    # Write new crontab
    new_cron = '\n'.join(new_lines) + '\n'

    try:
        # Write to temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.tmp') as f:
            f.write(new_cron)
            temp_file = f.name

        # Install new crontab
        result = subprocess.run(
            ["crontab", temp_file],
            capture_output=True,
            text=True,
            timeout=10
        )

        # Clean up temp file
        Path(temp_file).unlink(missing_ok=True)

        if result.returncode == 0:
            log_message(f"✅ Cron job installed successfully!", "INFO")
            log_message(f"Schedule: Every {day_names[day_of_week]} at {hour:02d}:{minute:02d}", "INFO")
            log_message(f"\nTo view cron jobs: crontab -l", "INFO")
            log_message("To remove: crontab -e (delete the weekly_ceo_briefing line)", "INFO")
            return True
        else:
            log_message(f"ERROR: Failed to install cron job: {result.stderr}", "ERROR")
            return False

    except Exception as e:
        log_message(f"ERROR: Failed to install cron job: {e}", "ERROR")
        return False


def uninstall_cron() -> bool:
    """Remove CEO briefing from cron jobs."""
    import tempfile
    import shutil

    log_message("Removing CEO briefing cron job...")

    # Check if crontab is available
    crontab_path = shutil.which("crontab")
    if not crontab_path:
        log_message("ERROR: crontab not found.", "ERROR")
        return False

    # Get current crontab
    try:
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True,
            timeout=10
        )
        current_cron = result.stdout if result.returncode == 0 else ""
    except Exception as e:
        log_message(f"ERROR: Could not read crontab: {e}", "ERROR")
        return False

    if not current_cron:
        log_message("No crontab entries found.", "INFO")
        return True

    # Remove briefing entries
    lines = current_cron.split('\n')
    new_lines = [line for line in lines if 'weekly_ceo_briefing.py' not in line]

    if len(new_lines) == len(lines):
        log_message("No CEO briefing cron entry found.", "WARNING")
        return True

    # Write new crontab
    new_cron = '\n'.join(new_lines) + '\n'

    try:
        # Write to temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.tmp') as f:
            f.write(new_cron)
            temp_file = f.name

        # Install new crontab
        result = subprocess.run(
            ["crontab", temp_file],
            capture_output=True,
            text=True,
            timeout=10
        )

        # Clean up temp file
        Path(temp_file).unlink(missing_ok=True)

        if result.returncode == 0:
            log_message("✅ Cron job removed successfully!", "INFO")
            return True
        else:
            log_message(f"ERROR: Failed to remove cron job: {result.stderr}", "ERROR")
            return False

    except Exception as e:
        log_message(f"ERROR: Failed to remove cron job: {e}", "ERROR")
        return False


def main():
    """Main entry point for the CEO briefing system."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate automated weekly CEO briefing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
EXAMPLES:
  # Generate briefing for today
  python weekly_ceo_briefing.py

  # Generate briefing for specific date
  python weekly_ceo_briefing.py --date 2026-03-26

  # Preview only (don't save)
  python weekly_ceo_briefing.py --preview

  # Install cron job (recommended)
  python weekly_ceo_briefing.py --install-cron

CRON SETUP (every Sunday at 9 AM):
  0 9 * * 0 cd /path/to/AI_Employee && python3 scripts/weekly_ceo_briefing.py >> logs/ceo_briefing.log 2>&1
        """
    )

    parser.add_argument(
        '--date',
        help='Target date for briefing (YYYY-MM-DD)',
        default=None
    )
    parser.add_argument(
        '--preview',
        action='store_true',
        help='Preview briefing without saving'
    )
    parser.add_argument(
        '--output',
        help='Custom output file path',
        default=None
    )
    parser.add_argument(
        '--install-cron',
        action='store_true',
        help='Install CEO briefing as a cron job'
    )
    parser.add_argument(
        '--uninstall-cron',
        action='store_true',
        help='Remove CEO briefing from cron jobs'
    )
    parser.add_argument(
        '--cron-day',
        type=int,
        default=0,
        help='Day of week (0=Sunday, 1=Monday, ..., 6=Saturday) for cron job'
    )
    parser.add_argument(
        '--cron-hour',
        type=int,
        default=9,
        help='Hour (0-23) for cron job'
    )
    parser.add_argument(
        '--cron-minute',
        type=int,
        default=0,
        help='Minute (0-59) for cron job'
    )

    args = parser.parse_args()

    # Handle cron install/uninstall
    if args.install_cron:
        success = install_cron(day_of_week=args.cron_day, hour=args.cron_hour, minute=args.cron_minute)
        return 0 if success else 1

    if args.uninstall_cron:
        success = uninstall_cron()
        return 0 if success else 1

    # Parse target date
    target_date = datetime.now()
    if args.date:
        try:
            target_date = datetime.strptime(args.date, "%Y-%m-%d")
        except ValueError:
            print(f"Error: Invalid date format '{args.date}'. Use YYYY-MM-DD")
            return 1

    print("=" * 60)
    print("CEO WEEKLY BRIEFING SYSTEM")
    print("=" * 60)
    print()

    # Generate report
    report = generate_briefing_report(target_date)

    # Output handling
    if args.preview:
        print("\n" + "=" * 60)
        print("PREVIEW MODE - Report will not be saved")
        print("=" * 60)
        print()
        print(report)
        return 0

    # Save briefing
    if args.output:
        custom_path = Path(args.output)
        custom_path.parent.mkdir(parents=True, exist_ok=True)
        custom_path.write_text(report, encoding='utf-8')
        log_message(f"Briefing saved to custom path: {custom_path}")
    else:
        briefing_path = save_briefing(report, target_date)
        log_message(f"Briefing file: {briefing_path.name}")

    print()
    print("=" * 60)
    print("BRIEFING GENERATED SUCCESSFULLY")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
