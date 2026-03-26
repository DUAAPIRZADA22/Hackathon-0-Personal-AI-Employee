#!/usr/bin/env python3
"""
AI Employee Scheduler - Automated task processing.

This script:
1. Loads environment variables from .env file
2. Checks Gmail for new emails (via Gmail watcher)
3. Checks the Inbox for new tasks
4. Runs the task-planner skill
5. Processes tasks automatically

Usage:
    python scripts/run_ai_employee.py              # Run once
    python scripts/run_ai_employee.py --daemon      # Run continuously
    python scripts/run_ai_employee.py --status      # Show status

Scheduled execution (recommended):
    Windows: Use Task Scheduler (see instructions below)
    Linux/Mac: Use cron (see instructions below)
"""

import os
import sys
import time
import json
import argparse
import logging
import platform
import subprocess
from datetime import datetime
from pathlib import Path
from logging.handlers import RotatingFileHandler

# ============ LOAD ENVIRONMENT VARIABLES ============
# Load .env file to make credentials available
ENV_FILE = Path(__file__).parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()
# =======================================

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent
INBOX_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Inbox"
NEEDS_ACTION_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Needs_Action"
DONE_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Done"
LOG_PATH = PROJECT_ROOT / "logs" / "ai_employee.log"
PROCESSED_DB = PROJECT_ROOT / "logs" / "processed_tasks.json"
SCAN_INTERVAL = 5 * 60  # 5 minutes default
# =======================================


def setup_logging():
    """Configure rotating log handler."""
    log_dir = LOG_PATH.parent
    log_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("ai_employee")
    logger.setLevel(logging.INFO)

    # Clear existing handlers
    logger.handlers.clear()

    # Rotating file handler (5MB max, keep 5 backups)
    file_handler = RotatingFileHandler(
        LOG_PATH,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setFormatter(
        logging.Formatter('%(asctime)s | %(levelname)s | %(message)s',
                         datefmt='%Y-%m-%d %H:%M:%S')
    )
    logger.addHandler(file_handler)

    # Console handler (only for daemon mode)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(
        logging.Formatter('%(asctime)s | %(message)s',
                         datefmt='%H:%M:%S')
    )
    logger.addHandler(console_handler)

    return logger


def load_processed_tasks():
    """Load database of processed tasks."""
    if PROCESSED_DB.exists():
        try:
            with open(PROCESSED_DB, 'r', encoding='utf-8') as f:
                return set(json.load(f))
        except (json.JSONDecodeError, IOError):
            pass
    return set()


def save_processed_tasks(processed_set):
    """Save database of processed tasks."""
    PROCESSED_DB.parent.mkdir(parents=True, exist_ok=True)
    with open(PROCESSED_DB, 'w', encoding='utf-8') as f:
        json.dump(list(processed_set), f, indent=2)


def get_inbox_files():
    """Get list of markdown files in Inbox."""
    if not INBOX_PATH.exists():
        return []
    return list(INBOX_PATH.glob("*.md"))


def create_task_plan(task_file):
    """Create a plan file for a task in Needs_Action."""
    content = task_file.read_text(encoding='utf-8')

    # Generate plan filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    plan_filename = f"Plan_{timestamp}.md"
    plan_path = NEEDS_ACTION_PATH / plan_filename

    # Create plan content
    plan_content = f"""# Task Plan

## Original Task
{content[:500]}{'...' if len(content) > 500 else ''}

---
*Source: Inbox/{task_file.name}*
*Created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*

---

## Objective
Process and complete the task from Inbox.

---

## Priority
- [ ] High
- [ ] Medium
- [ ] Low

---

## Requires Human Approval?
- [ ] Yes
- [ ] No

---

## Execution Plan

### Step 1: Review Task
**Action:** Read and understand the task requirements
**Output:** Clear understanding of objectives

### Step 2: Execute Task
**Action:** Perform the required actions
**Output:** Task completed or moved to appropriate status

### Step 3: Finalize
**Action:** Move task to Done or update status
**Output:** Task resolved

---

## Status
PENDING

---

*Plan created by: AI Employee Scheduler*
"""

    NEEDS_ACTION_PATH.mkdir(parents=True, exist_ok=True)
    plan_path.write_text(plan_content, encoding='utf-8')

    return plan_path


def process_inbox(logger):
    """Process all files in the Inbox."""
    processed = load_processed_tasks()
    inbox_files = get_inbox_files()

    if not inbox_files:
        logger.info("Inbox is empty")
        return 0

    new_files = [f for f in inbox_files if f.name not in processed]

    if not new_files:
        logger.info(f"No new files ( Inbox: {len(inbox_files)}, Processed: {len(processed)} )")
        return 0

    logger.info(f"Found {len(new_files)} new task(s)")

    processed_count = 0
    for task_file in new_files:
        try:
            logger.info(f"Processing: {task_file.name}")

            # Create task plan
            plan_path = create_task_plan(task_file)
            logger.info(f"  -> Plan created: {plan_path.name}")

            # Mark as processed
            processed.add(task_file.name)
            processed_count += 1

        except Exception as e:
            logger.error(f"  -> Error processing {task_file.name}: {e}")

    # Save processed database
    save_processed_tasks(processed)

    return processed_count


def get_status():
    """Get current status of all directories."""
    inbox_count = len(get_inbox_files())

    needs_action_count = 0
    plans_count = 0
    if NEEDS_ACTION_PATH.exists():
        needs_action_files = list(NEEDS_ACTION_PATH.glob("*.md"))
        needs_action_count = len(needs_action_files)
        plans_count = len([f for f in needs_action_files if f.name.startswith("Plan_")])

    done_count = 0
    if DONE_PATH.exists():
        done_count = len(list(DONE_PATH.glob("*.md")))

    log_size = 0
    if LOG_PATH.exists():
        log_size = LOG_PATH.stat().st_size

    return {
        "inbox": inbox_count,
        "needs_action": needs_action_count,
        "plans": plans_count,
        "done": done_count,
        "log_size_mb": log_size / 1024 / 1024 if log_size else 0
    }


def print_status():
    """Print current status to console."""
    status = get_status()

    print()
    print("=" * 50)
    print("         AI EMPLOYEE STATUS")
    print("=" * 50)
    print()
    print(f"[Inbox]")
    print(f"  Files: {status['inbox']}")
    print()
    print(f"[Needs Action]")
    print(f"  Total: {status['needs_action']}")
    print(f"  Plans: {status['plans']}")
    print()
    print(f"[Done]")
    print(f"  Files: {status['done']}")
    print()
    print(f"[Log]")
    print(f"  Size: {status['log_size_mb']:.2f} MB")
    print(f"  Path: {LOG_PATH}")
    print()
    print("=" * 50)
    print()


def run_once(logger):
    """Run a single processing cycle."""
    logger.info("=" * 50)
    logger.info("Starting AI Employee cycle")

    total_processed = 0

    # Step 1: Check Gmail for new emails
    logger.info("Step 1: Checking Gmail...")
    try:
        gmail_watcher = Path(__file__).parent / "watch_gmail.py"
        if gmail_watcher.exists():
            result = subprocess.run(
                [sys.executable, str(gmail_watcher), "--once"],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=str(Path(__file__).parent.parent)
            )
            if result.returncode == 0:
                # Count how many emails were processed from output
                for line in result.stdout.split('\n'):
                    if 'Created task:' in line or 'Created' in line:
                        logger.info(f"  Gmail: {line.strip()}")
            else:
                logger.warning(f"  Gmail watcher failed: {result.stderr[:200] if result.stderr else 'Unknown error'}")
        else:
            logger.debug("  Gmail watcher not found, skipping")
    except subprocess.TimeoutExpired:
        logger.warning("  Gmail watcher timed out")
    except Exception as e:
        logger.warning(f"  Gmail watcher error: {e}")

    # Step 2: Process vault inbox
    logger.info("Step 2: Processing vault inbox...")
    processed = process_inbox(logger)
    total_processed += processed

    # Step 3: Run Ralph Wiggum autonomous chaining
    logger.info("Step 3: Running autonomous task chaining...")
    try:
        ralph_wiggum = PROJECT_ROOT / "scripts" / "ralph_wiggum_loop.py"
        if ralph_wiggum.exists():
            result = subprocess.run(
                [sys.executable, str(ralph_wiggum), "--analyze", "--hours", "24"],
                capture_output=True,
                text=True,
                timeout=120,
                cwd=str(PROJECT_ROOT)
            )
            if result.returncode == 0:
                # Parse the JSON output to get stats
                try:
                    import json
                    ralph_result = json.loads(result.stdout)
                    analyzed = ralph_result.get('analyzed', 0)
                    chained = ralph_result.get('chained', 0)
                    logger.info(f"  Ralph: Analyzed {analyzed} tasks, chained {chained} follow-ups")
                except json.JSONDecodeError:
                    logger.info(f"  Ralph: Chaining complete")
            else:
                logger.warning(f"  Ralph Wiggum failed: {result.stderr[:200] if result.stderr else 'Unknown error'}")
        else:
            logger.debug("  Ralph Wiggum script not found, skipping")
    except subprocess.TimeoutExpired:
        logger.warning("  Ralph Wiggum timed out")
    except Exception as e:
        logger.warning(f"  Ralph Wiggum error: {e}")

    # Step 4: Check for LinkedIn posting tasks
    logger.info("Step 4: Checking LinkedIn posting tasks...")
    try:
        linkedin_tasks = list((NEEDS_ACTION_PATH.glob("linkedin_post_*.md")))
        if linkedin_tasks:
            logger.info(f"  Found {len(linkedin_tasks)} LinkedIn post(s) to publish")
            # Process first LinkedIn task (limit to one per cycle)
            for task_file in linkedin_tasks[:1]:
                try:
                    content = task_file.read_text(encoding='utf-8')
                    # Extract post content (between ## Post Content and ## Instructions)
                    if "## Post Content" in content and "## Instructions" in content:
                        start = content.index("## Post Content") + len("## Post Content")
                        end = content.index("## Instructions")
                        post_content = content[start:end].strip()

                        # Post to LinkedIn
                        linkedin_poster = PROJECT_ROOT / "scripts" / "post_linkedin.py"
                        result = subprocess.run(
                            [sys.executable, str(linkedin_poster), "--content", post_content],
                            capture_output=True,
                            text=True,
                            timeout=180,
                            cwd=str(PROJECT_ROOT)
                        )

                        if result.returncode == 0:
                            logger.info(f"  LinkedIn post published: {task_file.name}")
                            # Move task to Done
                            done_path = DONE_PATH / task_file.name
                            task_file.rename(done_path)
                            logger.info(f"  Moved to Done: {task_file.name}")
                        else:
                            logger.warning(f"  LinkedIn posting failed: {result.stderr[:200]}")
                except Exception as e:
                    logger.warning(f"  Error processing LinkedIn task: {e}")
        else:
            logger.debug("  No LinkedIn posts to publish")
    except Exception as e:
        logger.warning(f"  LinkedIn check error: {e}")

    # Get status
    status = get_status()
    logger.info(f"Cycle complete | Processed: {total_processed} | Inbox: {status['inbox']} | Plans: {status['plans']}")

    logger.info("=" * 50)

    return total_processed


def run_daemon(logger, interval_minutes=5):
    """Run continuously at specified interval."""
    interval_seconds = interval_minutes * 60

    logger.info("=" * 50)
    logger.info(f"AI Employee Daemon Started")
    logger.info(f"Platform: {platform.system()}")
    logger.info(f"Interval: {interval_minutes} minutes")
    logger.info("=" * 50)

    print(f"\nAI Employee running (PID: {os.getpid()})")
    print(f"Scanning every {interval_minutes} minutes...")
    print("Press Ctrl+C to stop\n")

    try:
        while True:
            run_once(logger)

            # Wait for next cycle
            logger.info(f"Sleeping {interval_minutes} minutes...")
            time.sleep(interval_seconds)

    except KeyboardInterrupt:
        logger.info("Stopped by user")
        print("\nAI Employee stopped")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AI Employee Scheduler",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Scheduled Execution Instructions:

WINDOWS (Task Scheduler):
1. Open Task Scheduler (taskschd.msc)
2. Create Basic Task -> Name: "AI Employee"
3. Trigger: Start a task - Daily
4. Advanced settings: Repeat every 5 minutes for 1 day
5. Action: Start a program
   - Program: python
   - Arguments: scripts\\run_ai_employee.py
   - Start in: C:\\Users\\3TEE\\OneDrive\\Desktop\\hackathon-0\\bronze-tier

LINUX/MAC (cron):
1. Open crontab: crontab -e
2. Add line:
   */5 * * * * cd /path/to/project && python scripts/run_ai_employee.py >> logs/scheduler.log 2>&1
3. Save and exit

To check logs:
    tail -f logs/ai_employee.log
        """
    )

    parser.add_argument("--daemon", action="store_true",
                        help="Run continuously (useful for testing)")
    parser.add_argument("--once", action="store_true",
                        help="Run single cycle and exit (default)")
    parser.add_argument("--status", action="store_true",
                        help="Show current status")
    parser.add_argument("--interval", type=int, default=5,
                        help="Scan interval in minutes (default: 5)")

    args = parser.parse_args()

    # Ensure directories exist
    INBOX_PATH.mkdir(parents=True, exist_ok=True)
    NEEDS_ACTION_PATH.mkdir(parents=True, exist_ok=True)
    DONE_PATH.mkdir(parents=True, exist_ok=True)

    # Setup logging
    logger = setup_logging()

    # Status mode
    if args.status:
        print_status()
        return

    # Daemon mode
    if args.daemon:
        run_daemon(logger, args.interval)
    else:
        # Once mode (default for scheduler)
        result = run_once(logger)
        sys.exit(0 if result >= 0 else 1)


if __name__ == "__main__":
    main()
