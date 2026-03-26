#!/usr/bin/env python3
"""
Silver Tier Agent Skill - Plan Tasks
=====================================
Implements the "Make a plan for tasks" behavior for the AI Employee.

When the user says "Make a plan for tasks", this skill:
1. Reads Needs_Action folder
2. Analyzes pending tasks
3. Creates a plan file in Plans/
4. Includes summary, execution order, risks, and strategy

This skill is remembered permanently and executed automatically.
"""

import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional


# ==========================================
# CONFIGURATION
# ==========================================

# Folder paths (relative to script location)
NEEDS_ACTION_FOLDER = "Needs_Action"
PLANS_FOLDER = "Plans"

# Plan file naming format
PLAN_TIMESTAMP_FORMAT = "%Y-%m-%d_%H-%M-%S"
DISPLAY_TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"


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
    Get current timestamp for display (YYYY-MM-DD HH:MM:SS).

    Returns:
        Formatted timestamp string
    """
    return datetime.now().strftime(DISPLAY_TIMESTAMP_FORMAT)


def get_plan_timestamp() -> str:
    """
    Get timestamp for plan filename (YYYY-MM-DD_HH-MM-SS).

    Returns:
        Formatted timestamp string for filenames
    """
    return datetime.now().strftime(PLAN_TIMESTAMP_FORMAT)


def ensure_folders_exist() -> None:
    """
    Create required folders if they don't exist.
    """
    folders = [NEEDS_ACTION_FOLDER, PLANS_FOLDER]

    for folder in folders:
        folder_path = get_folder_path(folder)
        folder_path.mkdir(parents=True, exist_ok=True)


# ==========================================
# STEP 1: READ NEEDS_ACTION FOLDER
# ==========================================

def get_task_files() -> List[Path]:
    """
    Step 1: Get all task files from Needs_Action folder.

    Returns:
        List of Path objects for all .md task files
    """
    needs_action_path = get_folder_path(NEEDS_ACTION_FOLDER)

    if not needs_action_path.exists():
        return []

    # Get all markdown files
    task_files = list(needs_action_path.glob("*.md"))

    return task_files


def parse_task_file(task_path: Path) -> Optional[Dict]:
    """
    Read and parse a task file to extract metadata.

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

        task_data = {'filename': task_path.name, 'content': content}

        if frontmatter_match:
            frontmatter = frontmatter_match.group(1)

            # Extract key-value pairs from frontmatter
            for line in frontmatter.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    task_data[key.strip()] = value.strip()

        # Extract task title from markdown heading
        title_match = re.search(r'^#\s+(.+)$', content, flags=re.MULTILINE)
        if title_match:
            task_data['title'] = title_match.group(1).strip()

        # Extract checklist items
        checklist_items = re.findall(r'^-\s*\[([ x])\]\s*(.+)$', content, flags=re.MULTILINE)
        if checklist_items:
            task_data['checklist'] = [
                {'done': status == 'x', 'text': text}
                for status, text in checklist_items
            ]
        else:
            task_data['checklist'] = []

        return task_data

    except Exception as e:
        print(f"[ERROR] Failed to read {task_path.name}: {e}")
        return None


# ==========================================
# STEP 2: ANALYZE PENDING TASKS
# ==========================================

def analyze_tasks(task_list: List[Dict]) -> Dict:
    """
    Step 2: Analyze all pending tasks and extract insights.

    Args:
        task_list: List of parsed task data dictionaries

    Returns:
        Dictionary with analysis results
    """
    analysis = {
        'total_tasks': len(task_list),
        'by_type': {},
        'by_priority': {},
        'by_status': {},
        'total_checklist_items': 0,
        'completed_checklist_items': 0,
        'tasks': task_list
    }

    for task in task_list:
        # Count by type
        task_type = task.get('type', 'unknown')
        analysis['by_type'][task_type] = analysis['by_type'].get(task_type, 0) + 1

        # Count by priority
        priority = task.get('priority', 'unknown')
        analysis['by_priority'][priority] = analysis['by_priority'].get(priority, 0) + 1

        # Count by status
        status = task.get('status', 'unknown')
        analysis['by_status'][status] = analysis['by_status'].get(status, 0) + 1

        # Count checklist items
        checklist = task.get('checklist', [])
        for item in checklist:
            analysis['total_checklist_items'] += 1
            if item['done']:
                analysis['completed_checklist_items'] += 1

    return analysis


# ==========================================
# STEP 3 & 4: CREATE PLAN FILE
# ==========================================

def generate_plan_content(analysis: Dict) -> str:
    """
    Step 4: Generate the complete plan file content.

    Args:
        analysis: Task analysis results

    Returns:
        Complete plan file content as string
    """
    timestamp = get_current_timestamp()

    # Build summary section
    summary = build_summary(analysis)

    # Build suggested order section
    suggested_order = build_suggested_order(analysis)

    # Build risks section
    risks = build_risks_section(analysis)

    # Build strategy section
    strategy = build_strategy_section(analysis)

    # Assemble complete plan
    plan_content = f"""# Task Plan - {timestamp}

## Summary of Pending Tasks

{summary}

## Suggested Order of Execution

{suggested_order}

## Risks or Unclear Items

{risks}

## Strategy

{strategy}

---
*Generated by Silver Tier Plan Tasks Skill*
"""

    return plan_content


def build_summary(analysis: Dict) -> str:
    """
    Build the summary section of the plan.

    Args:
        analysis: Task analysis results

    Returns:
        Summary text
    """
    total = analysis['total_tasks']

    if total == 0:
        return "No pending tasks found in Needs_Action folder."

    lines = [f"Found **{total} pending task(s)** in Needs_Action folder.\n"]

    # Task types
    if analysis['by_type']:
        lines.append("**By Type:**")
        for task_type, count in sorted(analysis['by_type'].items()):
            lines.append(f"- {task_type}: {count}")
        lines.append("")

    # Priorities
    if analysis['by_priority']:
        lines.append("**By Priority:**")
        priority_order = {'high': 0, 'medium': 1, 'low': 2, 'unknown': 3}
        sorted_priorities = sorted(
            analysis['by_priority'].items(),
            key=lambda x: priority_order.get(x[0], 99)
        )
        for priority, count in sorted_priorities:
            lines.append(f"- {priority.capitalize()}: {count}")
        lines.append("")

    # Status
    if analysis['by_status']:
        lines.append("**By Status:**")
        for status, count in sorted(analysis['by_status'].items()):
            lines.append(f"- {status}: {count}")
        lines.append("")

    # Checklist progress
    if analysis['total_checklist_items'] > 0:
        completed = analysis['completed_checklist_items']
        total_items = analysis['total_checklist_items']
        percentage = (completed / total_items) * 100 if total_items > 0 else 0
        lines.append(f"**Checklist Progress:** {completed}/{total_items} items completed ({percentage:.0f}%)")

    return "\n".join(lines)


def build_suggested_order(analysis: Dict) -> str:
    """
    Build the suggested execution order section.

    Args:
        analysis: Task analysis results

    Returns:
        Suggested order text
    """
    if not analysis['tasks']:
        return "No tasks to order."

    lines = []

    # Sort tasks by priority (high first) then by type
    priority_rank = {'high': 0, 'medium': 1, 'low': 2, 'unknown': 3}

    sorted_tasks = sorted(
        analysis['tasks'],
        key=lambda t: (
            priority_rank.get(t.get('priority', 'unknown'), 99),
            t.get('title', t['filename'])
        )
    )

    for i, task in enumerate(sorted_tasks, 1):
        title = task.get('title', task['filename'])
        priority = task.get('priority', 'unknown').upper()
        task_type = task.get('type', 'unknown')

        lines.append(f"{i}. **{title}** (Priority: {priority}, Type: {task_type})")

        # Add checklist preview
        checklist = task.get('checklist', [])
        if checklist:
            incomplete = [item['text'] for item in checklist if not item['done']]
            if incomplete:
                lines.append(f"   - Pending: {', '.join(incomplete[:2])}")
                if len(incomplete) > 2:
                    lines.append(f"     - and {len(incomplete) - 2} more item(s)")

        lines.append("")

    return "\n".join(lines)


def build_risks_section(analysis: Dict) -> str:
    """
    Build the risks and unclear items section.

    Args:
        analysis: Task analysis results

    Returns:
        Risks section text
    """
    risks = []
    unknown_count = analysis['by_priority'].get('unknown', 0)

    # Check for tasks without clear priorities
    if unknown_count > 0:
        risks.append(f"- **{unknown_count} task(s)** have undefined priority")

    # Check for tasks with incomplete checklists
    if analysis['total_checklist_items'] > analysis['completed_checklist_items']:
        pending = analysis['total_checklist_items'] - analysis['completed_checklist_items']
        risks.append(f"- **{pending} checklist item(s)** remain incomplete across tasks")

    # Check for empty descriptions
    empty_desc = sum(1 for t in analysis['tasks'] if not t.get('related_files') or t.get('related_files') == '[]')
    if empty_desc > 0:
        risks.append(f"- **{empty_desc} task(s)** have no related files specified")

    # Check for general_task type with no specifics
    general_tasks = analysis['by_type'].get('general_task', 0)
    if general_tasks > 0:
        risks.append(f"- **{general_tasks} general task(s)** may require further clarification")

    if not risks:
        return "No significant risks identified. All tasks appear well-defined."

    return "\n".join(risks)


def build_strategy_section(analysis: Dict) -> str:
    """
    Build the strategy section with reasoning.

    Args:
        analysis: Task analysis results

    Returns:
        Strategy paragraph
    """
    if not analysis['tasks']:
        return "No tasks to plan for. Consider adding tasks to the Needs_Action folder."

    total = analysis['total_tasks']

    # Build strategic reasoning
    strategy_parts = []

    # Opening
    strategy_parts.append(
        f"Based on the analysis of {total} pending task(s), the following approach is recommended:"
    )

    # Priority-based approach
    high_priority = analysis['by_priority'].get('high', 0)
    if high_priority > 0:
        strategy_parts.append(
            f"Start with the **{high_priority} high-priority task(s)** as they likely represent time-sensitive or critical work."
        )

    # Task type approach
    if analysis['by_type']:
        types = list(analysis['by_type'].keys())
        strategy_parts.append(
            f"The current workload consists primarily of **{', '.join(types)}** type tasks, which should be addressed in sequence."
        )

    # Completion strategy
    pending_items = analysis['total_checklist_items'] - analysis['completed_checklist_items']
    if pending_items > 0:
        strategy_parts.append(
            f"With **{pending_items} checklist item(s)** remaining, focus on completing individual checklist items before moving between tasks."
        )

    # Closing
    strategy_parts.append(
        "Work through tasks in the suggested order above, marking checklist items complete as you progress. Return to this plan if priorities change or new tasks are added."
    )

    return "\n\n".join(strategy_parts)


def create_plan_file(analysis: Dict) -> bool:
    """
    Step 3: Create the plan file in Plans folder.

    Args:
        analysis: Task analysis results

    Returns:
        True if plan file was created successfully, False otherwise
    """
    try:
        # Generate plan filename with timestamp
        timestamp = get_plan_timestamp()
        plan_filename = f"Plan_{timestamp}.md"
        plan_path = get_folder_path(PLANS_FOLDER) / plan_filename

        # Generate plan content
        plan_content = generate_plan_content(analysis)

        # Write plan file
        plan_path.write_text(plan_content, encoding="utf-8")

        print(f"[OK] Plan created: {plan_filename}")
        return True

    except Exception as e:
        print(f"[ERROR] Failed to create plan file: {e}")
        return False


# ==========================================
# MAIN WORKFLOW
# ==========================================

def make_plan_for_tasks() -> bool:
    """
    Main entry point: Make a plan for all pending tasks.

    This is the primary function called when "Make a plan for tasks"
    command is issued.

    Returns:
        True if plan was created successfully, False otherwise
    """
    print("\n" + "=" * 50)
    print("  SILVER TIER - PLAN TASKS")
    print("=" * 50)
    print(f"Started: {get_current_timestamp()}\n")

    # Ensure folders exist
    ensure_folders_exist()

    # Step 1: Get all task files
    print("[STEP 1] Reading Needs_Action folder...")
    task_files = get_task_files()
    print(f"  Found {len(task_files)} task file(s)")

    if not task_files:
        print("\n[INFO] No tasks to plan for")
        return False

    # Parse all tasks
    print("\n[STEP 2] Analyzing tasks...")
    task_list = []
    for task_path in task_files:
        task_data = parse_task_file(task_path)
        if task_data:
            task_list.append(task_data)
            print(f"  Parsed: {task_path.name}")

    # Analyze tasks
    analysis = analyze_tasks(task_list)
    print(f"  Analyzed: {analysis['total_tasks']} task(s)")

    # Step 3 & 4: Create plan file
    print("\n[STEP 3] Creating plan file...")
    success = create_plan_file(analysis)

    if success:
        print("\n" + "=" * 50)
        print("  PLAN CREATED SUCCESSFULLY")
        print("=" * 50)
        print(f"Completed: {get_current_timestamp()}")
        print("=" * 50 + "\n")
    else:
        print("\n[ERROR] Failed to create plan")

    return success


# ==========================================
# COMMAND LINE INTERFACE
# ==========================================

def main():
    """
    Entry point for command line usage.
    """
    make_plan_for_tasks()


if __name__ == "__main__":
    main()
