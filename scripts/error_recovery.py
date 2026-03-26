#!/usr/bin/env python3
"""
Error Recovery - Handle task failures with retry logic.

Usage:
    python scripts/error_recovery.py --file task.md --task "task_planner" --error "Description"
    python scripts/error_recovery.py --retry-from-errors
"""

import os
import sys
import time
import shutil
import argparse
from datetime import datetime
from pathlib import Path
from typing import Optional

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent
ERRORS_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Errors"
ERROR_LOG = PROJECT_ROOT / "logs" / "errors.log"
RETRY_DELAY = 300  # 5 minutes in seconds
# =======================================


def log_error(task_name: str, file_path: str, error_message: str) -> bool:
    """Log error to errors.log."""
    try:
        ERROR_LOG.parent.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        filename = Path(file_path).name if file_path else "unknown"

        log_entry = f"[{timestamp}] TASK: {task_name} | FILE: {filename} | ERROR: {error_message}\n"

        with open(ERROR_LOG, 'a', encoding='utf-8') as f:
            f.write(log_entry)

        return True
    except Exception as e:
        print(f"ERROR: Failed to log error - {e}")
        return False


def move_to_errors(file_path: str, task_name: str) -> Optional[Path]:
    """Move failed file to Errors directory."""
    try:
        source = Path(file_path)

        if not source.exists():
            print(f"ERROR: Source file not found: {file_path}")
            return None

        ERRORS_DIR.mkdir(parents=True, exist_ok=True)

        # Generate unique filename to prevent overwrites
        base_name = source.stem
        extension = source.suffix
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest_name = f"{base_name}_{timestamp}{extension}"
        dest_path = ERRORS_DIR / dest_name

        # Move file
        shutil.move(str(source), str(dest_path))

        # Create retrying flag file
        flag_file = ERRORS_DIR / f"{base_name}.retrying"
        flag_file.write_text(f"{task_name}|{timestamp}", encoding='utf-8')

        return dest_path
    except Exception as e:
        print(f"ERROR: Failed to move file - {e}")
        return None


def is_already_retrying(base_name: str) -> bool:
    """Check if a file is already being retried."""
    flag_file = ERRORS_DIR / f"{base_name}.retrying"
    return flag_file.exists()


def clear_retrying_flag(base_name: str) -> bool:
    """Clear the retrying flag."""
    try:
        flag_file = ERRORS_DIR / f"{base_name}.retrying"
        if flag_file.exists():
            flag_file.unlink()
        return True
    except Exception:
        return False


def wait_for_retry_delay():
    """Wait for the configured retry delay."""
    print(f"WAITING {RETRY_DELAY}s before retry...")
    time.sleep(RETRY_DELAY)


def execute_task(file_path: str, task_name: str) -> bool:
    """
    Execute a task based on its type.

    This is a placeholder - actual implementation would
    call the appropriate script based on task_name.
    """
    # Map task names to their execution scripts
    task_scripts = {
        "task_planner": ["python", "scripts/task_planner.py", "--file", file_path],
        "send_email": ["python", "scripts/send_email.py"],
        "post_linkedin": ["python", "scripts/post_linkedin.py"],
    }

    if task_name not in task_scripts:
        print(f"ERROR: Unknown task type: {task_name}")
        return False

    try:
        import subprocess
        cmd = task_scripts[task_name]
        result = subprocess.run(cmd, capture_output=True, timeout=120)

        if result.returncode == 0:
            return True
        else:
            return False
    except Exception as e:
        print(f"ERROR: Task execution failed - {e}")
        return False


def recover_from_errors():
    """Scan Errors folder and retry failed tasks."""
    if not ERRORS_DIR.exists():
        print("ERROR: No errors directory found")
        return False

    # Find all files that aren't retrying flags or logs
    error_files = [f for f in ERRORS_DIR.glob("*.md") if not f.name.endswith('.retrying')]

    if not error_files:
        print("No files to retry")
        return True

    recovered = 0
    failed = 0

    for error_file in error_files:
        base_name = error_file.stem
        # Remove timestamp suffix if present
        original_base = "_".join(base_name.split("_")[:-2]) if "_" in base_name else base_name

        if is_already_retrying(original_base):
            print(f"SKIP: {error_file.name} (already retrying)")
            continue

        # Read flag file to get task name
        flag_file = ERRORS_DIR / f"{original_base}.retrying"
        if flag_file.exists():
            task_name = flag_file.read_text(encoding='utf-8').split('|')[0]
        else:
            task_name = "unknown"

        print(f"RETRYING: {error_file.name}")

        # Wait before retry
        wait_for_retry_delay()

        # Execute task
        success = execute_task(str(error_file), task_name)

        if success:
            # Move back to appropriate folder
            try:
                # For now, move to Needs_Action for reprocessing
                target_dir = PROJECT_ROOT / "AI_Employee_Vault" / "Inbox"
                target_dir.mkdir(parents=True, exist_ok=True)

                # Use original base name for return
                return_file = target_dir / f"{original_base}.md"
                shutil.move(str(error_file), str(return_file))

                clear_retrying_flag(original_base)
                print(f"RECOVERY_SUCCESS: {error_file.name}")
                recovered += 1
            except Exception as e:
                print(f"ERROR: Could not return file - {e}")
                failed += 1
        else:
            print(f"RECOVERY_FAILED: {error_file.name}")
            clear_retrying_flag(original_base)
            failed += 1

    print(f"\nRecovered: {recovered} | Failed: {failed}")
    return True


def handle_error(file_path: str, task_name: str, error_message: str, immediate_retry: bool = False):
    """Handle an error by logging, moving, and optionally retrying."""
    # Log the error
    if not log_error(task_name, file_path, error_message):
        print("ERROR_RECORDED")
        return False

    print("ERROR_RECORDED")

    # Check if already retrying
    base_name = Path(file_path).stem
    if is_already_retrying(base_name):
        print("ALREADY_RETRYING")
        return False

    # Move to errors
    moved_path = move_to_errors(file_path, task_name)
    if not moved_path:
        return False

    print(f"MOVED_TO_ERRORS: {moved_path.name}")

    # Immediate retry if requested
    if immediate_retry:
        print(f"RETRYING {task_name}...")
        wait_for_retry_delay()
        success = execute_task(str(moved_path), task_name)

        if success:
            print("RECOVERY_SUCCESS")
            clear_retrying_flag(base_name)
            # Move file back to appropriate location
            target_dir = PROJECT_ROOT / "AI_Employee_Vault" / "Inbox"
            target_dir.mkdir(parents=True, exist_ok=True)
            return_file = target_dir / f"{base_name}.md"
            shutil.move(str(moved_path), str(return_file))
        else:
            print("RECOVERY_FAILED")
            clear_retrying_flag(base_name)
    else:
        print("RETRY_SCHEDULED")

    return True


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Error Recovery Handler")
    parser.add_argument("--file", help="Failed file path")
    parser.add_argument("--task", help="Task name (e.g., task_planner)")
    parser.add_argument("--error", help="Error message")
    parser.add_argument("--retry-from-errors", action="store_true", help="Retry all failed tasks")
    parser.add_argument("--immediate-retry", action="store_true", help="Retry immediately after moving")
    args = parser.parse_args()

    if args.retry_from_errors:
        success = recover_from_errors()
        sys.exit(0 if success else 1)

    elif args.file and args.task and args.error:
        success = handle_error(args.file, args.task, args.error, args.immediate_retry)
        sys.exit(0 if success else 1)

    else:
        print("ERROR: Either --retry-from-errors or (--file --task --error) required")
        sys.exit(1)


if __name__ == "__main__":
    main()
