#!/usr/bin/env python3
"""
Log Watcher - Monitor AI Employee logs and trigger autonomous workflows.

Usage:
    python scripts/log_watcher.py --daemon       # Run continuously
    python scripts/log_watcher.py --once         # Single scan
    python scripts/log_watcher.py --interval 30  # Custom interval
"""

import os
import sys
import time
import re
import logging
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent
WATCHER_LOG = PROJECT_ROOT / "logs" / "log_watcher.log"
MONITORED_LOGS = [
    PROJECT_ROOT / "logs" / "actions.log",
    PROJECT_ROOT / "logs" / "errors.log",
    PROJECT_ROOT / "AI_Employee_Vault" / "Logs" / "business.log"
]
SCAN_INTERVAL = 60  # seconds
ONCE_MODE = "--once" in sys.argv
# =======================================

# Position tracking for each log file
log_positions: Dict[Path, int] = {}


def setup_logging():
    """Configure structured logging."""
    WATCHER_LOG.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("log_watcher")
    logger.setLevel(logging.INFO)

    # Clear existing handlers
    logger.handlers.clear()

    # File handler with structured format
    file_handler = logging.FileHandler(WATCHER_LOG, encoding='utf-8')
    file_handler.setFormatter(
        logging.Formatter('[%(asctime)s] %(levelname)s | %(message)s',
                         datefmt='%Y-%m-%d %H:%M:%S')
    )
    logger.addHandler(file_handler)

    return logger


def get_log_position(log_file: Path) -> int:
    """Get the last read position for a log file."""
    return log_positions.get(log_file, 0)


def update_log_position(log_file: Path, position: int):
    """Update the last read position for a log file."""
    log_positions[log_file] = position


def read_new_entries(log_file: Path, logger: logging.Logger) -> List[str]:
    """Read new entries from a log file since last scan."""
    if not log_file.exists():
        return []

    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            # Seek to last position
            last_pos = get_log_position(log_file)
            f.seek(last_pos)

            # Read new content
            new_content = f.read()

            # Update position
            update_log_position(log_file, f.tell())

            if new_content:
                return new_content.split('\n')
            return []
    except Exception as e:
        logger.warning(f"Failed to read {log_file.name}: {e}")
        return []


def classify_entry(entry: str) -> str:
    """Classify a log entry by severity."""
    entry_lower = entry.lower()

    # Critical patterns requiring approval
    critical_patterns = [
        'authentication failed',
        'permission denied',
        'access denied',
        'security',
        'unauthorized',
        'data breach',
        'credentials'
    ]

    # Warning patterns
    warning_patterns = [
        'error',
        'failed',
        'timeout',
        'retry',
        'missing',
        'not found'
    ]

    for pattern in critical_patterns:
        if pattern in entry_lower:
            return 'CRITICAL'

    for pattern in warning_patterns:
        if pattern in entry_lower:
            return 'WARNING'

    return 'INFO'


def handle_pattern(entry: str, severity: str, logger: logging.Logger) -> bool:
    """Handle a detected pattern based on severity."""
    if severity == 'INFO':
        logger.info(f"PATTERN | INFO | {entry.strip()[:100]}")
        return True

    elif severity == 'WARNING':
        logger.warning(f"PATTERN | WARNING | {entry.strip()[:100]}")
        # Trigger error-recovery for task failures
        if 'task' in entry.lower() and 'fail' in entry.lower():
            try:
                import subprocess
                subprocess.run(
                    [sys.executable, "scripts/error_recovery.py", "--retry-from-errors"],
                    capture_output=True,
                    timeout=60
                )
                logger.info("ACTION | Triggered error-recovery")
            except Exception:
                pass
        return True

    elif severity == 'CRITICAL':
        logger.error(f"PATTERN | CRITICAL | {entry.strip()[:100]}")
        return create_approval_request(entry, logger)

    return True


def create_approval_request(entry: str, logger: logging.Logger) -> bool:
    """Create human approval request for critical events."""
    try:
        approval_dir = PROJECT_ROOT / "AI_Employee_Vault" / "Needs_Approval"
        approval_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        approval_file = approval_dir / f"critical_alert_{timestamp}.md"

        content = f"""# Critical Event Approval Required

## Event Detected
{entry.strip()}

---
*Timestamp: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
*Source: Log Watcher*
*Status: REQUIRES APPROVAL*

---
## Action Required

Review the critical event above and decide on action:

- To INVESTIGATE: Change Status to INVESTIGATING
- To RESOLVE: Change Status to RESOLVED
- To IGNORE: Change Status to IGNORED

---
**System will wait for your decision before proceeding.**
"""

        approval_file.write_text(content, encoding='utf-8')
        logger.info(f"APPROVAL_CREATED | {approval_file.name}")
        print(f"APPROVAL_CREATED: {approval_file.name}")
        return True

    except Exception as e:
        logger.error(f"Failed to create approval: {e}")
        return False


def scan_logs(logger: logging.Logger) -> int:
    """Scan all monitored logs and process new entries."""
    total_entries = 0

    for log_file in MONITORED_LOGS:
        new_entries = read_new_entries(log_file, logger)

        for entry in new_entries:
            if not entry.strip():
                continue

            total_entries += 1
            severity = classify_entry(entry)
            handle_pattern(entry, severity, logger)

    return total_entries


def print_status(logger: logging.Logger):
    """Print current watcher status."""
    print()
    print("=" * 50)
    print("           LOG WATCHER STATUS")
    print("=" * 50)
    print()
    print(f"[Monitored Logs]")

    for log_file in MONITORED_LOGS:
        exists = "[OK]" if log_file.exists() else "[X]"
        size = f"{log_file.stat().st_size} bytes" if log_file.exists() else "N/A"
        print(f"  {exists} {log_file.name} ({size})")

    print()
    print(f"[Watcher Log]")
    if WATCHER_LOG.exists():
        print(f"  File: {WATCHER_LOG}")
        print(f"  Size: {WATCHER_LOG.stat().st_size} bytes")
    else:
        print(f"  Not created yet")

    print()
    print("=" * 50)
    print()


def main():
    """Main entry point."""
    logger = setup_logging()

    parser = argparse.ArgumentParser(description="Log Watcher")
    parser.add_argument("--daemon", action="store_true", help="Run continuously")
    parser.add_argument("--once", action="store_true", help="Single scan")
    parser.add_argument("--interval", type=int, default=SCAN_INTERVAL, help="Scan interval")
    parser.add_argument("--status", action="store_true", help="Show status")
    args = parser.parse_args()

    # Update global mode
    global ONCE_MODE
    ONCE_MODE = args.once or args.status

    if args.status:
        print_status(logger)
        return

    logger.info("=" * 50)
    logger.info("Log Watcher Started")
    logger.info(f"Mode: {'Daemon' if args.daemon else 'Once'}")
    logger.info(f"Interval: {args.interval}s")
    logger.info("=" * 50)

    try:
        while True:
            # Scan logs
            entries_processed = scan_logs(logger)

            if entries_processed > 0:
                logger.info(f"SCAN | Processed {entries_processed} new entries")

            # Exit if once mode
            if ONCE_MODE:
                logger.info("SCAN_COMPLETE")
                break

            # Sleep until next scan
            time.sleep(args.interval)

    except KeyboardInterrupt:
        logger.info("STOPPED | Log watcher stopped by user")
    except Exception as e:
        logger.error(f"FATAL | {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
