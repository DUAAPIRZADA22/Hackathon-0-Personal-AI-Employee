#!/usr/bin/env python3
"""
Bronze Tier Log Manager
========================
Monitors log file sizes and prevents them from growing indefinitely.

When a log file exceeds 1 MB, it is renamed with a timestamp
and a fresh empty log file is created.

This is a Bronze Tier implementation - simple, clean, and modular.
"""

import os
from pathlib import Path
from datetime import datetime
from typing import List, Tuple


# ==========================================
# CONFIGURATION
# ==========================================

# Maximum file size before rotation (1 MB in bytes)
MAX_SIZE_BYTES = 1 * 1024 * 1024  # 1 MB

# Log files to monitor (relative paths)
MONITORED_LOGS = [
    "System_Log.md",
    "Logs/watcher_errors.log"
]

# Timestamp format for rotated log files
TIMESTAMP_FORMAT = "%Y-%m-%d"


# ==========================================
# CORE FUNCTIONS
# ==========================================

def get_script_directory() -> Path:
    """
    Get the directory where this script is located.

    Returns:
        Path object pointing to the script directory
    """
    return Path(__file__).parent.absolute()


def get_file_size(file_path: Path) -> int:
    """
    Get the size of a file in bytes.

    Args:
        file_path: Path to the file

    Returns:
        File size in bytes, or 0 if file doesn't exist
    """
    try:
        if file_path.exists():
            return file_path.stat().st_size
        return 0
    except Exception:
        return 0


def format_file_size(size_bytes: int) -> str:
    """
    Convert bytes to human-readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted string (e.g., "1.5 MB", "500 KB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def get_timestamp() -> str:
    """
    Get current timestamp in YYYY-MM-DD format.

    Returns:
        Timestamp string
    """
    return datetime.now().strftime(TIMESTAMP_FORMAT)


def rotate_log_file(file_path: Path) -> bool:
    """
    Rotate a log file by renaming it with a timestamp
    and creating a fresh empty file.

    Process:
    1. Generate new filename with timestamp
    2. Rename the existing file
    3. Create a new empty file with original name

    Args:
        file_path: Path to the log file to rotate

    Returns:
        True if rotation succeeded, False otherwise
    """
    try:
        # Step 1: Generate new filename with timestamp
        # Example: System_Log.md -> System_Log_2026-02-20.md
        timestamp = get_timestamp()
        stem = file_path.stem  # filename without extension
        suffix = file_path.suffix  # extension including dot

        # Build new filename: name_YYYY-MM-DD.extension
        new_name = f"{stem}_{timestamp}{suffix}"
        new_path = file_path.parent / new_name

        # Step 2: Rename the existing file
        file_path.rename(new_path)

        # Step 3: Create a fresh empty file with original name
        # Preserve the header for System_Log.md
        if file_path.name == "System_Log.md":
            header = "# Activity Log\n\n| Time | Task ID | Task Name | Action Details |\n|------|---------|-----------|----------------|\n"
            file_path.write_text(header, encoding="utf-8")
        elif file_path.name == "watcher_errors.log":
            # Error logs don't need a header
            file_path.write_text("", encoding="utf-8")
        else:
            # Generic empty file
            file_path.write_text("", encoding="utf-8")

        return True

    except Exception as e:
        print(f"[ERROR] Failed to rotate {file_path.name}: {e}")
        return False


def check_and_rotate_log(log_path: Path) -> Tuple[bool, str]:
    """
    Check if a log file needs rotation and perform it if needed.

    Args:
        log_path: Path to the log file

    Returns:
        Tuple of (was_rotated, message)
    """
    # Check if file exists
    if not log_path.exists():
        return False, "File does not exist"

    # Get file size
    size_bytes = get_file_size(log_path)
    size_human = format_file_size(size_bytes)

    # Check if size exceeds limit
    if size_bytes >= MAX_SIZE_BYTES:
        print(f"\n[ROTATE] {log_path.name}: {size_human} exceeds limit")

        # Perform rotation
        if rotate_log_file(log_path):
            timestamp = get_timestamp()
            return True, f"Rotated: {log_path.name} ({size_human}) -> {log_path.stem}_{timestamp}{log_path.suffix}"
        else:
            return False, f"Failed to rotate: {log_path.name}"

    return False, f"OK: {log_path.name} ({size_human})"


def process_all_logs() -> List[Tuple[bool, str]]:
    """
    Check and rotate all monitored log files.

    Returns:
        List of tuples (was_rotated, message) for each log
    """
    results = []
    script_dir = get_script_directory()

    print("=" * 50)
    print("  BRONZE TIER - LOG MANAGER")
    print("=" * 50)
    print(f"Max file size: {format_file_size(MAX_SIZE_BYTES)}")
    print("=" * 50)

    for log_file in MONITORED_LOGS:
        log_path = script_dir / log_file

        # Ensure parent directories exist
        log_path.parent.mkdir(parents=True, exist_ok=True)

        # Check and rotate if needed
        was_rotated, message = check_and_rotate_log(log_path)
        results.append((was_rotated, message))

        print(f"  {message}")

    print("=" * 50)

    return results


def print_summary(results: List[Tuple[bool, str]]) -> None:
    """
    Print a summary of the log management operation.

    Args:
        results: List of (was_rotated, message) tuples
    """
    rotated_count = sum(1 for was_rotated, _ in results if was_rotated)

    if rotated_count == 0:
        print("All log files are within size limits.")
    else:
        print(f"Rotated {rotated_count} log file(s).")


# ==========================================
# MAIN ENTRY POINT
# ==========================================

def main():
    """
    Main entry point for the log manager.

    Checks all monitored log files and rotates any that
    exceed the maximum size limit.
    """
    # Process all monitored logs
    results = process_all_logs()

    # Print summary
    print()
    print_summary(results)


if __name__ == "__main__":
    main()
