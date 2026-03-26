#!/usr/bin/env python3
"""
Human Approval - Monitor approval requests and wait for human decisions.

Usage:
    python scripts/request_approval.py          # Monitor continuously
    python scripts/request_approval.py --once   # Single check
    python scripts/request_approval.py --status # Show status
"""

import os
import sys
import time
import argparse
import logging
from datetime import datetime
from pathlib import Path

# ============ CONFIGURATION ============
APPROVAL_DIR = "AI_Employee_Vault/Needs_Approval"
LOG_PATH = "logs/actions.log"
DEFAULT_TIMEOUT = 60  # minutes
CHECK_INTERVAL = 5  # seconds
ONCE_MODE = "--once" in sys.argv
STATUS_MODE = "--status" in sys.argv
# =======================================


def setup_logging():
    """Configure logging to file."""
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(LOG_PATH, encoding='utf-8'),
        ]
    )
    return logging.getLogger(__name__)


def get_approval_files():
    """Get all pending approval files."""
    approval_dir = Path(APPROVAL_DIR)
    if not approval_dir.exists():
        return []

    return [f for f in approval_dir.glob("approval_*.md")
            if not f.suffix in [".approved", ".rejected", ".timeout"]]


def check_status(approval_file):
    """Check the current status of an approval file."""
    try:
        content = approval_file.read_text(encoding='utf-8')

        if "Status: APPROVED" in content:
            return "APPROVED"
        elif "Status: REJECTED" in content or "Status: DENIED" in content:
            return "REJECTED"
        else:
            return "PENDING"
    except Exception as e:
        logger.error(f"READ_ERROR | {approval_file.name} | {e}")
        return "ERROR"


def rename_outcome(approval_file, outcome):
    """Rename approval file based on outcome."""
    new_name = f"{approval_file.name}.{outcome.lower()}"

    try:
        approval_file.rename(approval_file.parent / new_name)
        logger.info(f"FILE_RENAMED | {approval_file.name} -> {new_name}")
        return True
    except Exception as e:
        logger.error(f"RENAME_FAILED | {approval_file.name} | {e}")
        return False


def wait_for_decision(approval_file, timeout_minutes):
    """Wait for human decision on an approval file."""
    timeout_seconds = timeout_minutes * 60
    start_time = time.time()

    logger.info(f"WAITING | {approval_file.name} | Timeout: {timeout_minutes}min")

    while time.time() - start_time < timeout_seconds:
        status = check_status(approval_file)

        if status == "APPROVED":
            rename_outcome(approval_file, "approved")
            logger.info(f"APPROVED | {approval_file.name}")
            print(f"APPROVED: {approval_file.name}")
            return True
        elif status == "REJECTED":
            rename_outcome(approval_file, "rejected")
            logger.info(f"REJECTED | {approval_file.name}")
            print(f"REJECTED: {approval_file.name}")
            return False
        elif status == "ERROR":
            return False

        time.sleep(CHECK_INTERVAL)

    # Timeout
    rename_outcome(approval_file, "timeout")
    logger.info(f"TIMEOUT | {approval_file.name}")
    print(f"TIMEOUT: {approval_file.name}")
    return False


def process_approvals(timeout_minutes):
    """Process all pending approval files."""
    pending_files = get_approval_files()

    if not pending_files:
        return 0

    count = 0
    for approval_file in pending_files:
        logger.info(f"PENDING_FOUND | {approval_file.name}")
        wait_for_decision(approval_file, timeout_minutes)
        count += 1

    return count


def print_status():
    """Print current approval status."""
    approval_dir = Path(APPROVAL_DIR)

    if not approval_dir.exists():
        print("\n[Needs_Approval]")
        print("  Status: Folder not found")
        return

    pending = get_approval_files()
    approved = list(approval_dir.glob("*.approved"))
    rejected = list(approval_dir.glob("*.rejected"))
    timeout = list(approval_dir.glob("*.timeout"))

    print()
    print("=" * 50)
    print("         HUMAN APPROVAL STATUS")
    print("=" * 50)
    print()
    print(f"[Pending Requests] ({len(pending)})")
    if pending:
        for f in pending:
            print(f"  - {f.name}")
    else:
        print("  (none)")
    print()

    print(f"[Approved] ({len(approved)})")
    if approved:
        for f in approved[:5]:
            print(f"  - {f.name}")
        if len(approved) > 5:
            print(f"  ... and {len(approved) - 5} more")
    else:
        print("  (none)")
    print()

    print(f"[Rejected] ({len(rejected)})")
    if rejected:
        for f in rejected[:5]:
            print(f"  - {f.name}")
        if len(rejected) > 5:
            print(f"  ... and {len(rejected) - 5} more")
    else:
        print("  (none)")
    print()

    print(f"[Timeout] ({len(timeout)})")
    if timeout:
        for f in timeout[:5]:
            print(f"  - {f.name}")
        if len(timeout) > 5:
            print(f"  ... and {len(timeout) - 5} more")
    else:
        print("  (none)")
    print()
    print("=" * 50)
    print()


def main():
    """Main entry point."""
    global logger
    logger = setup_logging()

    # Ensure approval directory exists
    os.makedirs(APPROVAL_DIR, exist_ok=True)

    parser = argparse.ArgumentParser(description="Human Approval Monitor")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT,
                        help=f"Timeout in minutes (default: {DEFAULT_TIMEOUT})")
    parser.add_argument("--interval", type=int, default=CHECK_INTERVAL,
                        help=f"Check interval in seconds (default: {CHECK_INTERVAL})")
    parser.add_argument("--status", action="store_true",
                        help="Show current approval status")
    parser.add_argument("--once", action="store_true",
                        help="Run single check and exit")
    args = parser.parse_args()

    # Update global modes
    global ONCE_MODE, STATUS_MODE
    ONCE_MODE = args.once
    STATUS_MODE = args.status

    # Status mode
    if STATUS_MODE:
        print_status()
        return

    logger.info("=" * 50)
    logger.info("Human Approval Monitor Started")
    logger.info(f"Timeout: {args.timeout} minutes")
    logger.info(f"Once Mode: {ONCE_MODE}")
    logger.info("=" * 50)

    try:
        while True:
            processed = process_approvals(args.timeout)

            if ONCE_MODE:
                logger.info("Once mode complete. Exiting.")
                break

            if processed == 0:
                time.sleep(args.interval)

    except KeyboardInterrupt:
        logger.info("Monitor stopped by user")
        print("\nStopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
