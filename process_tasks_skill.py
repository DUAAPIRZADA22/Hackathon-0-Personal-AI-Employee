#!/usr/bin/env python3
"""
Bronze Tier Agent Skill - Process Tasks
========================================
Implements the "Process tasks" behavior for the Bronze Tier AI Employee.

When the user says "Process tasks", this skill:
1. Opens Needs_Action folder
2. Reads each task file
3. Understands the task requirements
4. Marks status as completed
5. Moves file to Done folder
6. Updates Dashboard.md
7. Appends to System_Log.md

This skill is remembered permanently and executed automatically.
"""

import os
import re
import shutil
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional


# ==========================================
# WINDOWS ENCODING FIX
# ==========================================

# Configure stdout for UTF-8 on Windows
if sys.platform == 'win32':
    try:
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except Exception:
        pass  # Fallback to default if this fails


# ==========================================
# CONFIGURATION
# ==========================================

# Folder paths (relative to script location)
NEEDS_ACTION_FOLDER = "Needs_Action"
DONE_FOLDER = "Done"
LOGS_FOLDER = "Logs"

# File names
DASHBOARD_FILE = "Dashboard.md"
SYSTEM_LOG_FILE = "System_Log.md"


# ==========================================
# UTILITY FUNCTIONS
# ==========================================

def get_folder_path(folder_name: str) -> Path:
    """
    Get the absolute path for a folder relative to the script location.

    Args:
        folder_name: Name of the folder (e.g., "Needs_Action")

    Returns:
        Path object pointing to the folder
    """
    script_dir = Path(__file__).parent.absolute()
    return script_dir / folder_name


def get_current_timestamp() -> str:
    """
    Get a human-readable timestamp in the format: YYYY-MM-DD HH:MM:SS

    Returns:
        Formatted timestamp string
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def ensure_folders_exist() -> None:
    """
    Create required folders if they don't exist.
    """
    folders = [NEEDS_ACTION_FOLDER, DONE_FOLDER, LOGS_FOLDER]

    for folder in folders:
        folder_path = get_folder_path(folder)
        folder_path.mkdir(parents=True, exist_ok=True)


# ==========================================
# STEP 1: OPEN NEEDS_ACTION FOLDER
# ==========================================

def get_task_files() -> List[Path]:
    """
    Step 1: Open Needs_Action folder and get all task files.

    Returns:
        List of Path objects for all .md files in Needs_Action
    """
    needs_action_path = get_folder_path(NEEDS_ACTION_FOLDER)

    if not needs_action_path.exists():
        print(f"[WARNING] Needs_Action folder not found")
        return []

    # Get all markdown files
    task_files = list(needs_action_path.glob("*.md"))

    print(f"[INFO] Found {len(task_files)} task file(s) in Needs_Action")

    return task_files


# ==========================================
# STEP 2: READ EACH TASK FILE
# ==========================================

def parse_task_file(task_path: Path) -> Optional[Dict[str, str]]:
    """
    Step 2: Read and parse a task file to extract metadata.

    Args:
        task_path: Path to the task file

    Returns:
        Dictionary with parsed task data, or None if parsing failed
    """
    try:
        content = task_path.read_text(encoding="utf-8")

        # Parse YAML frontmatter (between --- markers)
        frontmatter_match = re.search(
            r'^---\n(.*?)\n---',
            content,
            flags=re.DOTALL
        )

        if not frontmatter_match:
            print(f"[WARNING] No frontmatter found in {task_path.name}")
            return None

        frontmatter = frontmatter_match.group(1)

        # Extract key-value pairs from frontmatter
        task_data = {}
        for line in frontmatter.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                task_data[key.strip()] = value.strip()

        # Extract task title from markdown heading
        title_match = re.search(r'^#\s+(.+)$', content, flags=re.MULTILINE)
        if title_match:
            task_data['title'] = title_match.group(1).strip()

        # Store the filename and original content
        task_data['filename'] = task_path.name
        task_data['content'] = content

        return task_data

    except Exception as e:
        print(f"[ERROR] Failed to read {task_path.name}: {e}")
        return None


# ==========================================
# STEP 3: UNDERSTAND THE TASK
# ==========================================

def understand_task(task_data: Dict[str, str]) -> Dict[str, str]:
    """
    Step 3: Analyze the task to understand what action is needed.

    Args:
        task_data: Parsed task data dictionary

    Returns:
        Dictionary with task understanding and action plan
    """
    task_type = task_data.get('type', 'unknown')
    status = task_data.get('status', 'pending')
    source = task_data.get('source', 'unknown')

    # Build understanding based on task type
    understanding = {
        'task_type': task_type,
        'original_status': status,
        'source': source,
        'action_taken': 'Task processed and completed'
    }

    # Add specific understanding based on type
    if task_type == 'file_review':
        understanding['description'] = (
            "File review task - reviewed file and marked as completed"
        )
    elif task_type == 'unknown':
        understanding['description'] = (
            "Generic task - processed and marked as completed"
        )
    else:
        understanding['description'] = (
            f"{task_type} task - processed and marked as completed"
        )

    return understanding


# ==========================================
# STEP 4: MARK STATUS AS COMPLETED
# ==========================================

def mark_task_completed(task_data: Dict[str, str]) -> str:
    """
    Step 4: Update task file by changing status from pending to completed.

    Args:
        task_data: Parsed task data dictionary

    Returns:
        Updated task file content
    """
    content = task_data['content']

    # Replace status: pending with status: completed
    updated_content = re.sub(
        r'^status:\s*pending$',
        'status: completed',
        content,
        flags=re.MULTILINE
    )

    # Add completion timestamp if not present
    if 'completed_at:' not in updated_content:
        # Insert after created_at line
        updated_content = re.sub(
            r'^(created_at:\s*.+)$',
            r'\1\ncompleted_at: ' + get_current_timestamp(),
            updated_content,
            flags=re.MULTILINE
        )

    return updated_content


# ==========================================
# STEP 5: MOVE FILE TO DONE FOLDER
# ==========================================

def move_to_done_folder(task_path: Path, updated_content: str) -> bool:
    """
    Step 5: Move the processed task file to the Done folder.

    Args:
        task_path: Original path to the task file
        updated_content: Updated file content with completed status

    Returns:
        True if move was successful, False otherwise
    """
    done_path = get_folder_path(DONE_FOLDER)
    destination = done_path / task_path.name

    try:
        # Write updated content to destination
        destination.write_text(updated_content, encoding="utf-8")

        # Delete original file (no duplicates)
        task_path.unlink()

        print(f"[OK] Moved {task_path.name} to Done")
        return True

    except Exception as e:
        print(f"[ERROR] Failed to move {task_path.name}: {e}")
        return False


# ==========================================
# STEP 6: UPDATE DASHBOARD.MD
# ==========================================

def update_dashboard(task_data: Dict[str, str], understanding: Dict[str, str]) -> bool:
    """
    Step 6: Update Dashboard.md with completed task.

    Args:
        task_data: Parsed task data dictionary
        understanding: Task understanding dictionary

    Returns:
        True if update was successful, False otherwise
    """
    dashboard_path = get_folder_path("") / DASHBOARD_FILE

    try:
        # Read current dashboard
        if not dashboard_path.exists():
            content = create_default_dashboard()
        else:
            content = dashboard_path.read_text(encoding="utf-8")

        # Prepare task entry for Completed Tasks section
        task_id = task_data.get('title', task_data['filename'])
        timestamp = get_current_timestamp()
        task_entry = f"| {task_id} | {task_data.get('filename', 'N/A')} | {timestamp} |"

        # Add to Completed Tasks section
        if "## Completed Tasks" in content:
            # Find the table and add entry
            content = re.sub(
                r'(## Completed Tasks.*?\|.*?\|.*?\|.*?\|)(\n)',
                r'\1\n' + task_entry + r'\2',
                content,
                flags=re.DOTALL
            )

        # Remove from Pending Tasks if present
        if "## Pending Tasks" in content:
            # Remove the task line if it exists
            task_name = task_data.get('filename', '')
            content = re.sub(
                rf'\|\s*{re.escape(task_name)}\s*\|.*?\|',
                '',
                content,
                flags=re.MULTILINE
            )

        # Write updated dashboard
        dashboard_path.write_text(content, encoding="utf-8")

        print(f"[OK] Updated Dashboard.md")
        return True

    except Exception as e:
        print(f"[ERROR] Failed to update Dashboard.md: {e}")
        return False


def create_default_dashboard() -> str:
    """
    Create a default Dashboard.md content if it doesn't exist.

    Returns:
        Default dashboard content as string
    """
    return """# Bronze Tier AI Employee - Dashboard

---

## Pending Tasks

> Tasks awaiting action are tracked in the `Needs_Action/` folder.

| Task ID | Title | Status | Priority |
|---------|-------|--------|----------|

---

## Completed Tasks

> Finished tasks are archived in the `Done/` folder.

| Task ID | Title | Completed Date |
|---------|-------|----------------|

---

## System Notes

> Important updates, reminders, and system status information.

- **Last Updated**: {timestamp}
- **System Status**: 🟢 Online
- **Active Tasks**: 0

---

*This dashboard is automatically managed. Manual updates may be overwritten.*
""".format(timestamp=get_current_timestamp())


# ==========================================
# STEP 7: APPEND TO SYSTEM_LOG.MD
# ==========================================

def append_to_system_log(task_data: Dict[str, str], understanding: Dict[str, str]) -> bool:
    """
    Step 7: Append log entry to System_Log.md.

    Simple format: | Task ID | Task Name | Action Details |

    Args:
        task_data: Parsed task data dictionary
        understanding: Task understanding dictionary

    Returns:
        True if append was successful, False otherwise
    """
    log_path = get_folder_path("") / SYSTEM_LOG_FILE

    try:
        # Read existing log or create header
        if log_path.exists():
            existing_content = log_path.read_text(encoding="utf-8")
        else:
            existing_content = "# Activity Log\n\n| Time | Task ID | Task Name | Action Details |\n|------|---------|-----------|----------------|\n"

        # Extract task ID from title (format: "TASK-001 - Review File")
        title = task_data.get('title', task_data['filename'])
        if ' - ' in title:
            task_id = title.split(' - ')[0]
            task_name = title.split(' - ', 1)[1]
        else:
            task_id = "N/A"
            task_name = title

        # Prepare new log entry (simple table format)
        timestamp = get_current_timestamp()

        # Create detailed action description
        source_file = task_data.get('filename', 'unknown')
        action_details = f"processed {task_name.lower()} for {source_file} -> moved to done"

        log_entry = f"| {timestamp} | {task_id} | {task_name} | {action_details} |\n"

        # Append entry
        updated_content = existing_content.rstrip() + "\n" + log_entry

        # Write updated log
        log_path.write_text(updated_content, encoding="utf-8")

        print(f"[OK] Updated System_Log.md")
        return True

    except Exception as e:
        print(f"[ERROR] Failed to update System_Log.md: {e}")
        return False


# ==========================================
# ERROR HANDLING & LOGGING
# ==========================================

def log_error(error_message: str, task_info: str = "") -> None:
    """
    Log errors to System_Log.md for later review.

    Simple format: | Task ID | Task Name | Action Details |

    Args:
        error_message: Description of the error
        task_info: Additional context about the task
    """
    log_path = get_folder_path("") / SYSTEM_LOG_FILE

    try:
        # Read existing log or create header
        if log_path.exists():
            existing_content = log_path.read_text(encoding="utf-8")
        else:
            existing_content = "# Activity Log\n\n| Time | Task ID | Task Name | Action Details |\n|------|---------|-----------|----------------|\n"

        timestamp = get_current_timestamp()

        # Create simple table entry for error
        # Extract task ID if available
        task_id = "ERROR"
        task_name = task_info if task_info else "System"
        action_details = f"Error: {error_message}"

        error_entry = f"| {timestamp} | {task_id} | {task_name} | {action_details} |\n"

        # Append error entry
        updated_content = existing_content.rstrip() + "\n" + error_entry

        log_path.write_text(updated_content, encoding="utf-8")

    except Exception:
        # If logging fails, at least print to console
        print(f"[CRITICAL] Failed to log error: {error_message}")


# ==========================================
# MAIN PROCESS WORKFLOW
# ==========================================

def process_single_task(task_path: Path) -> bool:
    """
    Process a single task through all steps.

    Args:
        task_path: Path to the task file

    Returns:
        True if task was processed successfully, False otherwise
    """
    print(f"\n[PROCESSING] {task_path.name}")

    try:
        # Step 2: Read task file
        task_data = parse_task_file(task_path)
        if not task_data:
            log_error(f"Failed to parse task file", task_path.name)
            return False

        # Step 3: Understand task
        understanding = understand_task(task_data)
        print(f"  Type: {understanding['task_type']}")
        print(f"  Status: {understanding['original_status']}")

        # Step 4: Mark as completed
        updated_content = mark_task_completed(task_data)
        print(f"  Status updated: pending -> completed")

        # Step 5: Move to Done
        if not move_to_done_folder(task_path, updated_content):
            log_error("Failed to move task to Done folder", task_path.name)
            return False

        # Step 6: Update Dashboard
        if not update_dashboard(task_data, understanding):
            log_error("Failed to update Dashboard", task_path.name)
            # Continue anyway - task is already moved

        # Step 7: Append to System Log
        if not append_to_system_log(task_data, understanding):
            print(f"[WARNING] Failed to update System_Log")
            # Continue anyway - task is already processed

        print(f"[SUCCESS] Task completed: {task_path.name}")
        return True

    except Exception as e:
        error_msg = f"Unexpected error processing task: {str(e)}"
        print(f"[ERROR] {error_msg}")
        log_error(error_msg, task_path.name)
        return False


def process_tasks() -> Dict[str, int]:
    """
    Main entry point: Process all tasks in Needs_Action folder.

    This is the primary function called when "Process tasks" command is issued.

    Returns:
        Dictionary with processing statistics
    """
    print("\n" + "=" * 50)
    print("  BRONZE TIER - PROCESS TASKS")
    print("=" * 50)
    print(f"Started: {get_current_timestamp()}\n")

    # Ensure folders exist
    ensure_folders_exist()

    # Step 1: Get all task files
    task_files = get_task_files()

    if not task_files:
        print("[INFO] No tasks to process")
        return {"total": 0, "successful": 0, "failed": 0}

    # Process each task
    stats = {"total": len(task_files), "successful": 0, "failed": 0}

    for task_path in task_files:
        if process_single_task(task_path):
            stats["successful"] += 1
        else:
            stats["failed"] += 1

    # Print summary
    print("\n" + "=" * 50)
    print("  PROCESSING SUMMARY")
    print("=" * 50)
    print(f"Total tasks: {stats['total']}")
    print(f"Successful: {stats['successful']}")
    print(f"Failed: {stats['failed']}")
    print(f"Completed: {get_current_timestamp()}")
    print("=" * 50 + "\n")

    return stats


# ==========================================
# COMMAND LINE INTERFACE
# ==========================================

def main():
    """
    Entry point for command line usage.
    """
    process_tasks()


if __name__ == "__main__":
    main()
