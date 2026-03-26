

#!/usr/bin/env python3
"""
Vault Watcher - Monitors Inbox for new markdown files and triggers AI workflow.

Usage:
    python scripts/watch_inbox.py       # Run continuous watcher
    python scripts/watch_inbox.py --once # Single scan only
    python scripts/watch_inbox.py --status # Show status only
"""

import os
import sys
import json
import hashlib
import time
import logging
from datetime import datetime
from pathlib import Path
import subprocess

# ============ CONFIGURATION ============
INBOX_PATH = "AI_Employee_Vault/Inbox"
SCAN_INTERVAL = 20  # seconds between scans
LOG_PATH = "logs/actions.log"
PROCESSED_DB = "logs/processed_files.json"
ONCE_MODE = "--once" in sys.argv
STATUS_MODE = "--status" in sys.argv
# =======================================


def setup_logging():
    """Configure logging to file with timestamps."""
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


def print_status():
    """Print current watcher status."""
    processed_files = load_processed_files()
    inbox_files = get_markdown_files()

    print()
    print("=" * 50)
    print("           VAULT WATCHER STATUS")
    print("=" * 50)
    print()
    print(f"[Inbox Status]")
    print(f"  Location: {INBOX_PATH}")
    print(f"  Files: {len(inbox_files)}")

    if inbox_files:
        for f in inbox_files:
            print(f"    - {f.name}")
    else:
        print(f"    (empty)")
    print()

    print(f"[Processed Files]")
    print(f"  Total: {len(processed_files)}")
    print()

    print(f"[Log]")
    if os.path.exists(LOG_PATH):
        log_size = os.path.getsize(LOG_PATH)
        print(f"  File: {LOG_PATH}")
        print(f"  Size: {log_size} bytes")
    else:
        print(f"  No log file found")
    print()

    print(f"[Database]")
    if os.path.exists(PROCESSED_DB):
        print(f"  File: {PROCESSED_DB}")
        print(f"  Status: OK")
    else:
        print(f"  No database found")
    print()
    print("=" * 50)
    print()


def load_processed_files():
    """Load the database of previously processed files."""
    if os.path.exists(PROCESSED_DB):
        try:
            with open(PROCESSED_DB, 'r', encoding='utf-8') as f:
                return set(json.load(f))
        except (json.JSONDecodeError, IOError) as e:
            logger.warning(f"Could not load processed files DB: {e}")
            return set()
    return set()


def save_processed_files(processed_set):
    """Save the database of processed files."""
    os.makedirs(os.path.dirname(PROCESSED_DB), exist_ok=True)
    try:
        with open(PROCESSED_DB, 'w', encoding='utf-8') as f:
            json.dump(list(processed_set), f, indent=2)
    except IOError as e:
        logger.error(f"Could not save processed files DB: {e}")


def get_file_hash(filepath):
    """Generate SHA256 hash of file contents for duplicate detection."""
    try:
        with open(filepath, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()
    except (IOError, OSError) as e:
        logger.warning(f"Could not read file {filepath}: {e}")
        return None


def get_markdown_files():
    """Get list of all .md files in the Inbox."""
    inbox = Path(INBOX_PATH)
    if not inbox.exists():
        logger.warning(f"Inbox path does not exist: {INBOX_PATH}")
        return []

    return [f for f in inbox.glob("*.md") if f.is_file()]


def trigger_ai_workflow(filepath):
    """
    Trigger the AI employee workflow for a single file.

    This would typically call run_ai_employee.py --once --file <filepath>
    For now, it logs the action and marks as processed.
    """
    logger.info(f"TRIGGER | Processing: {filepath.name}")

    try:
        # Placeholder for actual workflow invocation
        # subprocess.run([sys.executable, "run_ai_employee.py", "--once", "--file", str(filepath)],
        #                capture_output=True, timeout=300)

        # Simulate workflow completion
        time.sleep(0.5)
        logger.info(f"COMPLETED | {filepath.name}")

        return True
    except subprocess.TimeoutExpired:
        logger.error(f"TIMEOUT | {filepath.name} - Workflow took too long")
        return False
    except Exception as e:
        logger.error(f"ERROR | {filepath.name} - {e}")
        return False


def process_new_files(processed_set):
    """Scan inbox and process any new files."""
    md_files = get_markdown_files()

    if not md_files:
        return 0

    new_count = 0

    for filepath in md_files:
        file_hash = get_file_hash(filepath)

        if file_hash is None:
            continue

        if file_hash in processed_set:
            logger.debug(f"SKIP | {filepath.name} (already processed)")
            continue

        # New file detected
        logger.info(f"DETECTED | {filepath.name}")
        new_count += 1

        # Trigger workflow
        success = trigger_ai_workflow(filepath)

        # Mark as processed regardless of outcome to avoid infinite loops
        processed_set.add(file_hash)

        if success:
            logger.info(f"PROCESSED | {filepath.name}")

    # Save updated database
    if new_count > 0:
        save_processed_files(processed_set)

    return new_count


def main():
    """Main watcher loop."""
    global logger

    # Status mode - show info and exit
    if STATUS_MODE:
        print_status()
        return

    logger = setup_logging()

    logger.info("=" * 50)
    logger.info("Vault Watcher Started")
    logger.info(f"Inbox: {INBOX_PATH}")
    logger.info(f"Scan Interval: {SCAN_INTERVAL}s")
    logger.info(f"Once Mode: {ONCE_MODE}")
    logger.info("=" * 50)

    # Ensure Inbox exists
    os.makedirs(INBOX_PATH, exist_ok=True)

    # Load processed files database
    processed_files = load_processed_files()
    logger.info(f"Loaded {len(processed_files)} previously processed files")

    try:
        while True:
            # Scan and process
            new_files = process_new_files(processed_files)

            if new_files > 0:
                logger.info(f"Processed {new_files} new file(s)")
            else:
                logger.debug("No new files found")

            # Exit if once mode
            if ONCE_MODE:
                logger.info("Once mode complete. Exiting.")
                break

            # Sleep before next scan
            logger.debug(f"Sleeping {SCAN_INTERVAL}s...")
            time.sleep(SCAN_INTERVAL)

    except KeyboardInterrupt:
        logger.info("Watcher stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
