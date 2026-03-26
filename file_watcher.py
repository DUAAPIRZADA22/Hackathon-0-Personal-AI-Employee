#!/usr/bin/env python3
"""
Bronze Tier File Watcher
========================
Monitors the Inbox folder for new files and automatically creates
task files in the Needs_Action folder.

This is a Bronze Tier implementation - simple, clean, and modular.
"""

import os
import time
import json
from pathlib import Path
from datetime import datetime
from typing import Set, Dict, Tuple


# ==========================================
# CONFIGURATION
# ==========================================

# Folder paths (relative to script location)
INBOX_FOLDER = "Inbox"
NEEDS_ACTION_FOLDER = "Needs_Action"
PROCESSED_FILES_DB = "Logs/processed_files.json"
TASK_COUNTER_FILE = "Logs/task_counter.txt"
ERRORS_LOG_FILE = "Logs/watcher_errors.log"

# Monitoring settings
CHECK_INTERVAL = 5  # seconds between checks


# ==========================================
# CORE FUNCTIONS
# ==========================================

def get_folder_path(folder_name: str) -> Path:
    """
    Get the absolute path for a folder relative to the script location.

    Args:
        folder_name: Name of the folder (e.g., "Inbox")

    Returns:
        Path object pointing to the folder
    """
    # Get the directory where this script is located
    script_dir = Path(__file__).parent.absolute()
    return script_dir / folder_name


def ensure_folders_exist() -> None:
    """
    Create required folders if they don't exist.
    This ensures the script doesn't fail on first run.
    """
    folders = [INBOX_FOLDER, NEEDS_ACTION_FOLDER, "Logs"]

    for folder in folders:
        folder_path = get_folder_path(folder)
        folder_path.mkdir(parents=True, exist_ok=True)


def load_processed_files() -> Set[str]:
    """
    Load the list of already processed files to avoid duplicates.

    Uses JSON format for reliable tracking.
    Each entry stores the filename and when it was processed.

    Returns:
        Set of filenames that have already been processed
    """
    db_path = get_folder_path("") / PROCESSED_FILES_DB

    if not db_path.exists():
        return set()

    try:
        with open(db_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Extract just the filenames from the JSON structure
            return set(data.get("processed_files", {}).keys())
    except json.JSONDecodeError:
        print(f"Warning: Corrupted JSON in {PROCESSED_FILES_DB}, starting fresh")
        return set()
    except Exception as e:
        print(f"Warning: Could not read processed files database: {e}")
        return set()


def save_processed_file(filename: str) -> None:
    """
    Add a filename to the processed files database.

    Args:
        filename: Name of the file to mark as processed
    """
    db_path = get_folder_path("") / PROCESSED_FILES_DB

    try:
        # Load existing data
        if db_path.exists():
            with open(db_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = {"processed_files": {}}

        # Add/update the file entry with timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        data["processed_files"][filename] = {
            "processed_at": timestamp,
            "filename": filename
        }

        # Write back to file
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with open(db_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    except Exception as e:
        print(f"Warning: Could not save to processed files database: {e}")


def get_current_timestamp() -> str:
    """
    Get a human-readable timestamp in the format: YYYY-MM-DD HH:MM:SS

    Returns:
        Formatted timestamp string
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log_error(error_message: str) -> None:
    """
    Log an error to the watcher errors log file.

    Args:
        error_message: Description of the error that occurred
    """
    error_log_path = get_folder_path("") / ERRORS_LOG_FILE

    try:
        # Ensure Logs folder exists
        error_log_path.parent.mkdir(parents=True, exist_ok=True)

        # Format: [YYYY-MM-DD HH:MM:SS] ERROR: <error_message>
        timestamp = get_current_timestamp()
        log_entry = f"[{timestamp}] ERROR: {error_message}\n"

        # Append to error log
        with open(error_log_path, "a", encoding="utf-8") as f:
            f.write(log_entry)

    except Exception:
        # If error logging fails, at least print to console
        print(f"CRITICAL: Could not write to error log: {error_message}")


def get_next_task_number() -> int:
    """
    Get the next task number from the counter file.

    Returns:
        Next task number (starts at 1 if no counter file exists)
    """
    counter_path = get_folder_path("") / TASK_COUNTER_FILE

    if counter_path.exists():
        try:
            with open(counter_path, "r", encoding="utf-8") as f:
                return int(f.read().strip()) + 1
        except Exception:
            return 1
    return 1


def save_task_number(number: int) -> None:
    """
    Save the current task number to the counter file.

    Args:
        number: Task number to save
    """
    counter_path = get_folder_path("") / TASK_COUNTER_FILE

    try:
        counter_path.parent.mkdir(parents=True, exist_ok=True)
        with open(counter_path, "w", encoding="utf-8") as f:
            f.write(str(number))
    except Exception as e:
        print(f"Warning: Could not save task counter: {e}")


def generate_task_id() -> str:
    """
    Generate a simple unique task ID.

    Returns:
        Simple task ID string (e.g., TASK-001, TASK-002)
    """
    number = get_next_task_number()
    save_task_number(number)
    return f"TASK-{number:03d}"


def create_task_file(source_filename: str) -> Tuple[bool, str]:
    """
    Create a task file in the Needs_Action folder for a new file.

    Args:
        source_filename: Name of the file that triggered the task

    Returns:
        Tuple of (success: bool, task_id: str)
        - success: True if task file was created successfully, False otherwise
        - task_id: The generated task ID (or empty string if failed)
    """
    task_id = generate_task_id()
    timestamp = get_current_timestamp()

    # Create safe filename for the task file (simple: just task ID)
    task_filename = f"{task_id}.md"

    # Build the task file content using the structured template
    task_title = f"Review File: {source_filename}"

    task_content = f"""---
type: general_task
status: pending
priority: medium
created_at: {timestamp}
related_files: ["Inbox/{source_filename}"]
---

# {task_id} - {task_title}

## Description
A new file has been added to Inbox. Review and decide on the necessary actions.

## Checklist
- [ ] Review the file in `Inbox/{source_filename}`
- [ ] Decide what action is needed
- [ ] Take next steps (if any)

## Notes
Created automatically by file_watcher.py for new Inbox file.
"""

    # Write the task file
    task_path = get_folder_path(NEEDS_ACTION_FOLDER) / task_filename

    try:
        with open(task_path, "w", encoding="utf-8") as f:
            f.write(task_content)
        return True, task_id
    except Exception as e:
        print(f"Error: Could not create task file: {e}")
        return False, ""


def scan_inbox(processed_files: Set[str], show_skipped: bool = False) -> Dict[str, bool]:
    """
    Scan the Inbox folder for new files.

    Args:
        processed_files: Set of filenames already processed
        show_skipped: If True, print debug info for skipped files

    Returns:
        Dictionary mapping new filenames to their processing status
    """
    inbox_path = get_folder_path(INBOX_FOLDER)

    # Ensure Inbox folder exists
    if not inbox_path.exists():
        # Try to create it if missing
        try:
            inbox_path.mkdir(parents=True, exist_ok=True)
            log_error("Inbox folder was missing, created automatically")
        except Exception as e:
            log_error(f"Cannot create Inbox folder: {str(e)}")
            return {}

    results = {}

    try:
        # Get all files in Inbox (not directories)
        for item in inbox_path.iterdir():
            if item.is_file():
                filename = item.name

                # Check if already processed
                if filename in processed_files:
                    # Debug output for skipped files
                    if show_skipped:
                        print(f"[SKIP] Already processed: {filename}")
                    continue

                # This is a new file - process it
                print(f"\n[NEW] Found new file: {filename}")

                # Create task file
                success, task_id = create_task_file(filename)
                if success:
                    save_processed_file(filename)
                    processed_files.add(filename)
                    results[filename] = True
                    print(f"[OK] Created task: {task_id}")
                else:
                    results[filename] = False
                    print(f"[FAIL] Could not create task for: {filename}")

    except Exception as e:
        # Log scanning errors but don't crash
        error_msg = f"Error scanning inbox folder: {str(e)}"
        print(f"[ERROR] {error_msg}")
        log_error(error_msg)

    return results


def print_startup_info() -> None:
    """
    Print startup information to the console.
    """
    print("=" * 50)
    print("  BRONZE TIER - FILE WATCHER")
    print("=" * 50)
    print(f"Started: {get_current_timestamp()}")
    print(f"Monitoring: {INBOX_FOLDER}/")
    print(f"Output: {NEEDS_ACTION_FOLDER}/")
    print(f"Database: {PROCESSED_FILES_DB}")
    print(f"Check interval: {CHECK_INTERVAL} seconds")
    print("=" * 50)
    print("\nDebug Mode: Will show skipped files on first scan")
    print("Waiting for new files...\n")


# ==========================================
# MAIN LOOP
# ==========================================

def main():
    """
    Main execution loop for the file watcher.

    This runs continuously until interrupted (Ctrl+C).
    All errors are caught and logged to prevent crashes.
    """
    # Ensure all required folders exist (Inbox, Needs_Action, Logs)
    ensure_folders_exist()

    # Load previously processed files
    processed_files = load_processed_files()

    # Print startup information
    print_startup_info()

    if processed_files:
        print(f"Loaded {len(processed_files)} previously processed file(s)")
        print()

    # Track if this is the first scan (for debug output)
    first_scan = True

    try:
        # Main monitoring loop - wrapped in error handling
        while True:
            try:
                # Scan inbox for new files
                # Show skipped files on first scan for debug info
                new_files = scan_inbox(processed_files, show_skipped=first_scan)
                first_scan = False  # Only show skipped on first scan

            except Exception as e:
                # Log the error but don't crash - keep watching
                error_msg = f"Failed to scan inbox: {str(e)}"
                print(f"[ERROR] {error_msg}")
                log_error(error_msg)

            # Wait before next check
            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        # Handle graceful exit on Ctrl+C
        print("\n\n" + "=" * 50)
        print("File watcher stopped by user")
        print(f"Stopped: {get_current_timestamp()}")
        print("=" * 50)

    except Exception as e:
        # Catch any unexpected errors at the top level
        error_msg = f"Unexpected error in main loop: {str(e)}"
        print(f"[CRITICAL] {error_msg}")
        log_error(error_msg)
        print("\nFile watcher stopped due to critical error.")


# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
