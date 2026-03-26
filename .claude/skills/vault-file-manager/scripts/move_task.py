#!/usr/bin/env python3
"""
Vault File Manager - Move files between vault workflow directories.
"""

import os
import sys
import argparse
from pathlib import Path


# Vault directories
VAULT_BASE = "AI_Employee_Vault"
VALID_DESTINATIONS = ["Inbox", "Needs_Action", "Done"]


def move_task(file_path, destination):
    """Move a task file to the specified vault directory."""

    # Validate destination
    if destination not in VALID_DESTINATIONS:
        print(f"ERROR: Invalid destination. Must be one of: {', '.join(VALID_DESTINATIONS)}")
        sys.exit(1)

    # Resolve source path
    source = Path(file_path)
    if not source.is_absolute():
        source = Path.cwd() / source

    # Check source exists
    if not source.exists():
        print(f"ERROR: Source file not found: {file_path}")
        sys.exit(1)

    # Build destination path
    dest_dir = Path.cwd() / VAULT_BASE / destination
    dest_file = dest_dir / source.name

    # Ensure destination directory exists
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"ERROR: Cannot create destination directory: {e}")
        sys.exit(1)

    # Check if destination file already exists
    if dest_file.exists():
        print(f"ERROR: Destination file already exists: {dest_file}")
        sys.exit(1)

    # Move the file
    try:
        source.rename(dest_file)
        print("MOVE_SUCCESS")
        sys.exit(0)
    except Exception as e:
        print(f"ERROR: Failed to move file: {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Move task file within vault")
    parser.add_argument("--file", required=True, help="Source file path")
    parser.add_argument("--to", required=True, help="Destination directory")
    args = parser.parse_args()

    move_task(args.file, args.to)
