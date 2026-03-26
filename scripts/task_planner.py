#!/usr/bin/env python3
"""
Task Planner - Create execution plans for tasks from Inbox.

Usage:
    python scripts/task_planner.py              # Process all Inbox tasks
    python scripts/task_planner.py --file task.md  # Process specific file
"""

import os
import sys
import argparse
from datetime import datetime
from pathlib import Path

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent
INBOX_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Inbox"
NEEDS_ACTION_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Needs_Action"
# =======================================


def analyze_task(content):
    """Analyze task content and determine priority."""
    content_lower = content.lower()

    # Determine priority
    priority = "Medium"
    if any(word in content_lower for word in ["urgent", "asap", "immediately", "critical"]):
        priority = "High"
    elif any(word in content_lower for word in ["low priority", "when possible", "eventually"]):
        priority = "Low"

    # Check if approval needed
    needs_approval = any(word in content_lower for word in [
        "send email", "post", "publish", "delete", "money", "payment",
        "external", "public", "important", "approval"
    ])

    return priority, needs_approval


def create_plan(task_file):
    """Create a plan file for a task."""
    content = task_file.read_text(encoding='utf-8')
    priority, needs_approval = analyze_task(content)

    # Generate plan filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    plan_filename = f"Plan_{timestamp}.md"
    plan_path = NEEDS_ACTION_PATH / plan_filename

    # Create plan content
    plan_content = f"""# Task Plan

## Original Task
{content[:1000]}{'...' if len(content) > 1000 else ''}

---
*Source: Inbox/{task_file.name}*
*Created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*

---

## Objective
Process and complete the task from Inbox.

---

## Priority
- [{'x' if priority == 'High' else ' '} ] High
- [{'x' if priority == 'Medium' else ' '} ] Medium
- [{'x' if priority == 'Low' else ' '} ] Low

---

## Requires Human Approval?
- [{'x' if needs_approval else ' '} ] Yes
- [{' ' if needs_approval else 'x'}] No

{f'*If Yes, specify what needs approval: External action required*' if needs_approval else ''}

---

## Step-by-Step Plan

### Step 1: Review Task
**Action:** Read and understand the task requirements
**Output:** Clear understanding of objectives
**Notes:** Check for missing information or dependencies

### Step 2: Execute Task
**Action:** Perform the required actions
**Output:** Task completed or moved to appropriate status
**Notes:** Document any issues encountered

### Step 3: Finalize
**Action:** Move task to Done or update status
**Output:** Task resolved
**Notes:** Verify completion

---

## Estimated Complexity
- [{' ' if len(content) > 500 else 'x'}] Simple (1-2 steps, straightforward)
- [{'x' if 200 < len(content) <= 500 else ' '} ] Moderate (3-5 steps, some coordination)
- [{'x' if len(content) > 500 else ' '} ] Complex (6+ steps, multiple dependencies)

---

## Status
PENDING

---

*Plan created by: Task Planner Skill*
"""

    # Write plan file
    NEEDS_ACTION_PATH.mkdir(parents=True, exist_ok=True)
    plan_path.write_text(plan_content, encoding='utf-8')

    return plan_path, priority, needs_approval


def process_task(task_file):
    """Process a single task file."""
    try:
        plan_path, priority, needs_approval = create_plan(task_file)
        print(f"PLAN_CREATED | {task_file.name} -> {plan_path.name}")
        print(f"  Priority: {priority} | Needs Approval: {needs_approval}")
        return True
    except Exception as e:
        print(f"ERROR | {task_file.name} - {e}")
        return False


def process_all():
    """Process all files in Inbox."""
    if not INBOX_PATH.exists():
        print(f"ERROR | Inbox not found: {INBOX_PATH}")
        return 1

    md_files = list(INBOX_PATH.glob("*.md"))

    if not md_files:
        print("INFO | Inbox is empty")
        return 0

    print(f"INFO | Found {len(md_files)} task(s) in Inbox")

    success = 0
    for task_file in md_files:
        if process_task(task_file):
            success += 1

    print(f"INFO | Created {success}/{len(md_files)} plan(s)")
    return 0 if success == len(md_files) else 1


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Task Planner - Create execution plans")
    parser.add_argument("--file", help="Process specific task file")
    parser.add_argument("--all", action="store_true", help="Process all Inbox tasks (default)")
    args = parser.parse_args()

    # Ensure directories exist
    INBOX_PATH.mkdir(parents=True, exist_ok=True)
    NEEDS_ACTION_PATH.mkdir(parents=True, exist_ok=True)

    if args.file:
        # Process specific file
        task_file = Path(args.file)
        if not task_file.exists():
            task_file = INBOX_PATH / args.file

        if not task_file.exists():
            print(f"ERROR | File not found: {args.file}")
            return 1

        return 0 if process_task(task_file) else 1
    else:
        # Process all (default)
        return process_all()


if __name__ == "__main__":
    sys.exit(main())
