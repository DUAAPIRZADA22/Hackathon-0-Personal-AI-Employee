#!/usr/bin/env python3
"""
Ralph Wiggum Loop - Autonomous Multi-Step Task Chaining

This module implements autonomous task chaining that:
- Analyzes completed tasks to identify next logical steps
- Automatically generates follow-up tasks
- Chains related tasks together
- Learns from patterns

Usage:
    python scripts/ralph_wiggum_loop.py --analyze
    python scripts/ralph_wiggum_loop.py --chain <task_id>
    python scripts/ralph_wiggum_loop.py --daemon
"""

import os
import sys
import json
import time
import argparse
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables from .env file
ENV_FILE = PROJECT_ROOT / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Setup logging
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
RALPH_LOG = LOG_DIR / "ralph_wiggum.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(RALPH_LOG, encoding='utf-8'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("ralph-wiggum")

# Vault paths
VAULT = PROJECT_ROOT / "AI_Employee_Vault"
DONE_DIR = VAULT / "Done"
INBOX_DIR = VAULT / "Inbox"
NEEDS_ACTION_DIR = VAULT / "Needs_Action"

# Chain patterns - maps completed task types to follow-up actions
CHAIN_PATTERNS = {
    # Social media patterns
    "linkedin": [
        {"action": "generate_insights", "delay_hours": 24, "description": "Generate insights report from LinkedIn post"},
        {"action": "create_followup", "delay_hours": 48, "description": "Create follow-up content based on engagement"}
    ],
    "facebook": [
        {"action": "generate_insights", "delay_hours": 24, "description": "Generate Facebook insights report"},
        {"action": "schedule_related", "delay_hours": 72, "description": "Schedule related Facebook content"}
    ],
    "twitter": [
        {"action": "check_metrics", "delay_hours": 12, "description": "Check tweet metrics"},
        {"action": "create_thread", "delay_hours": 24, "description": "Create follow-up tweet thread"}
    ],
    "instagram": [
        {"action": "check_engagement", "delay_hours": 24, "description": "Check Instagram engagement metrics"},
        {"action": "create_story", "delay_hours": 48, "description": "Create Instagram story follow-up"}
    ],

    # Email patterns
    "email": [
        {"action": "schedule_followup", "delay_hours": 72, "description": "Schedule follow-up email if no response"},
        {"action": "log_contact", "delay_hours": 0, "description": "Log contact in CRM"}
    ],

    # Accounting patterns
    "invoice": [
        {"action": "schedule_reminder", "delay_hours": 168, "description": "Schedule payment reminder (1 week)"},
        {"action": "update_forecast", "delay_hours": 0, "description": "Update revenue forecast"}
    ],
    "expense": [
        {"action": "categorize_expense", "delay_hours": 0, "description": "Categorize and tag expense"},
        {"action": "update_budget", "delay_hours": 0, "description": "Update budget tracking"}
    ],

    # Task patterns
    "meeting": [
        {"action": "send_summary", "delay_hours": 1, "description": "Send meeting summary email"},
        {"action": "create_tasks", "delay_hours": 2, "description": "Create action items from meeting"}
    ],
    "report": [
        {"action": "schedule_next", "delay_hours": 168, "description": "Schedule next week's report"},
        {"action": "archive_data", "delay_hours": 24, "description": "Archive report data"}
    ]
}


def detect_task_type(content: str) -> str:
    """Detect the type of task from content."""
    content_lower = content.lower()

    # Social media detection
    if any(kw in content_lower for kw in ["linkedin", "linked in", "post to linkedin"]):
        return "linkedin"
    if any(kw in content_lower for kw in ["facebook", "fb post", "post to facebook"]):
        return "facebook"
    if any(kw in content_lower for kw in ["twitter", "tweet", "post to twitter", "x.com"]):
        return "twitter"
    if any(kw in content_lower for kw in ["instagram", "insta", "ig post"]):
        return "instagram"

    # Email detection
    if any(kw in content_lower for kw in ["email", "send email", "mail", "gmail"]):
        return "email"

    # Accounting detection
    if any(kw in content_lower for kw in ["invoice", "send invoice", "billing"]):
        return "invoice"
    if any(kw in content_lower for kw in ["expense", "cost", "spent", "payment"]):
        return "expense"

    # Meeting detection
    if any(kw in content_lower for kw in ["meeting", "call", "zoom", "discuss"]):
        return "meeting"

    # Report detection
    if any(kw in content_lower for kw in ["report", "summary", "briefing", "analysis"]):
        return "report"

    return "general"


def analyze_completed_task(task_file: Path) -> dict[str, Any]:
    """Analyze a completed task file to extract information."""
    try:
        content = task_file.read_text(encoding='utf-8')

        return {
            "file": str(task_file),
            "name": task_file.stem,
            "content": content,
            "completed_time": datetime.fromtimestamp(task_file.stat().st_mtime),
            "type": detect_task_type(content),
            "has_chaining": "RALPH_CHAINED" in content
        }
    except Exception as e:
        logger.error(f"Failed to analyze {task_file}: {e}")
        return {}


def generate_followup_task(original_task: dict[str, Any], followup: dict[str, Any]) -> Optional[str]:
    """Generate a follow-up task file."""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        task_id = f"ralph_chain_{timestamp}"
        filename = f"{task_id}.md"
        filepath = NEEDS_ACTION_DIR / filename

        # Build task content
        content = f"""# {followup['description']}

## Original Task
{original_task['name']}

## Chain Information
- Chain Type: {original_task['type']}
- Original Completed: {original_task['completed_time'].strftime('%Y-%m-%d %H:%M:%S')}
- Follow-up Triggered: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Action Required
{followup['description']}

---
*RALPH_CHAINED from {original_task['name']}*
*Auto-generated by Ralph Wiggum Loop*
"""

        filepath.write_text(content, encoding='utf-8')

        logger.info(f"FOLLOWUP_CREATED | {task_id} | from: {original_task['name']}")
        return str(filepath)
    except Exception as e:
        logger.error(f"Failed to create follow-up: {e}")
        return None


def chain_task(original_task: dict[str, Any]) -> list[str]:
    """Chain follow-up tasks based on the original task type."""
    task_type = original_task.get("type", "general")
    followups = CHAIN_PATTERNS.get(task_type, [])

    created = []
    for followup in followups:
        filepath = generate_followup_task(original_task, followup)
        if filepath:
            created.append(filepath)

    return created


def analyze_recent_tasks(hours: int = 24) -> dict[str, Any]:
    """Analyze recently completed tasks for chaining opportunities."""
    try:
        if not DONE_DIR.exists():
            return {"analyzed": 0, "chained": 0, "tasks": []}

        cutoff = datetime.now() - timedelta(hours=hours)
        tasks_analyzed = []
        tasks_chained = 0

        for task_file in DONE_DIR.glob("*.md"):
            task = analyze_completed_task(task_file)
            if not task:
                continue

            # Only process tasks completed since cutoff
            if task['completed_time'] < cutoff:
                continue

            # Skip already chained tasks
            if task['has_chaining']:
                continue

            tasks_analyzed.append(task)

        # Chain the tasks
        for task in tasks_analyzed:
            followups = chain_task(task)
            if followups:
                tasks_chained += 1

                # Mark original as chained
                try:
                    content = task_file.read_text(encoding='utf-8')
                    content += f"\n\n---\n*RALPH_CHAINED at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"
                    task_file.write_text(content, encoding='utf-8')
                except:
                    pass

        return {
            "success": True,
            "analyzed": len(tasks_analyzed),
            "chained": tasks_chained,
            "tasks": [t['name'] for t in tasks_analyzed]
        }
    except Exception as e:
        return {"success": False, "error": str(e), "analyzed": 0, "chained": 0}


def get_chain_stats() -> dict[str, Any]:
    """Get statistics about Ralph Wiggum chaining activity."""
    try:
        if not RALPH_LOG.exists():
            return {"success": True, "total_chained": 0, "by_type": {}}

        content = RALPH_LOG.read_text(encoding='utf-8')

        # Count chains
        total_chained = content.count("FOLLOWUP_CREATED")

        # Count by type
        by_type = {}
        for line in content.split('\n'):
            if "FOLLOWUP_CREATED" in line:
                for task_type in CHAIN_PATTERNS.keys():
                    if task_type.upper() in line.upper():
                        by_type[task_type] = by_type.get(task_type, 0) + 1

        return {
            "success": True,
            "total_chained": total_chained,
            "by_type": by_type,
            "log_file": str(RALPH_LOG)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def daemon_mode(interval_minutes: int = 60):
    """Run Ralph Wiggum loop in daemon mode."""
    logger.info("RALPH_WIGGUM_DAEMON Started")

    while True:
        try:
            result = analyze_recent_tasks(hours=24)
            logger.info(f"RALPH_CYCLE | Analyzed: {result.get('analyzed', 0)} | Chained: {result.get('chained', 0)}")

        except Exception as e:
            logger.error(f"RALPH_DAEMON_ERROR | {e}")

        time.sleep(interval_minutes * 60)


def main():
    parser = argparse.ArgumentParser(description="Ralph Wiggum Loop - Autonomous Task Chaining")
    parser.add_argument("--analyze", action="store_true", help="Analyze recent completed tasks")
    parser.add_argument("--chain", type=str, help="Chain from specific task file")
    parser.add_argument("--daemon", action="store_true", help="Run as daemon")
    parser.add_argument("--interval", type=int, default=60, help="Daemon interval in minutes")
    parser.add_argument("--stats", action="store_true", help="Show chaining statistics")
    parser.add_argument("--hours", type=int, default=24, help="Hours to look back for analysis")
    args = parser.parse_args()

    if args.stats:
        stats = get_chain_stats()
        print(json.dumps(stats, indent=2, default=str))

    elif args.analyze:
        result = analyze_recent_tasks(hours=args.hours)
        print(json.dumps(result, indent=2, default=str))

    elif args.chain:
        task_path = Path(args.chain)
        if task_path.exists():
            task = analyze_completed_task(task_path)
            followups = chain_task(task)
            print(f"[OK] Chained {len(followups)} follow-up tasks")
            for f in followups:
                print(f"  - {f}")
        else:
            print(f"[X] Task file not found: {args.chain}")

    elif args.daemon:
        daemon_mode(interval_minutes=args.interval)

    else:
        print("Ralph Wiggum Loop - Autonomous Task Chaining")
        print("Use --analyze, --chain, --daemon, or --stats")


if __name__ == "__main__":
    main()
