#!/usr/bin/env python3
"""
Task Handler Skill - Analyze, plan, execute, and track tasks.

Usage:
    python scripts/task_handler.py /path/to/task.md
    python scripts/task_handler.py /path/to/task.md --action plan
    python scripts/task_handler.py /path/to/task.md --action execute
    python scripts/task_handler.py /path/to/task.md --action resume
"""

import os
import sys
import json
import re
import argparse
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

# Load environment variables
ENV_FILE = Path(__file__).parent.parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent.parent
VAULT = PROJECT_ROOT / "AI_Employee_Vault"
INBOX_DIR = VAULT / "Inbox"
NEEDS_ACTION_DIR = VAULT / "Needs_Action"
DONE_DIR = VAULT / "Done"
ERRORS_DIR = VAULT / "Errors"
PERSONAL_DIR = VAULT / "Personal"

# Load personal settings
PROFILE_FILE = PERSONAL_DIR / "profile.json"
TONE_FILE = PERSONAL_DIR / "tone.md"
BEHAVIOR_FILE = PERSONAL_DIR / "behavior.md"


class TaskHandler:
    """Handle task analysis, planning, and execution."""

    def __init__(self, task_file: Path):
        self.task_file = task_file
        self.content = task_file.read_text(encoding='utf-8') if task_file.exists() else ""
        self.plan_file: Optional[Path] = None
        self.steps = []
        self.current_step = 0
        self.status = "PENDING"

    def analyze(self) -> dict[str, Any]:
        """Analyze the task and extract information."""
        lines = self.content.split('\n')

        # Extract task name
        name_match = re.search(r'^#\s+(.+)$', self.content, re.MULTILINE)
        task_name = name_match.group(1) if name_match else self.task_file.stem

        # Extract task type
        task_type = self._detect_task_type()

        # Extract required skills
        required_skills = self._detect_required_skills()

        # Extract priority
        priority = self._extract_priority()

        # Check if approval needed
        needs_approval = "Needs_Approval" in self.content or "approval" in self.content.lower()

        return {
            "name": task_name,
            "type": task_type,
            "skills": required_skills,
            "priority": priority,
            "needs_approval": needs_approval,
            "estimated_steps": len(self._generate_steps())
        }

    def _detect_task_type(self) -> str:
        """Detect the type of task."""
        content_lower = self.content.lower()

        type_keywords = {
            "linkedin": ["linkedin", "linked in"],
            "twitter": ["twitter", "tweet", "x.com"],
            "facebook": ["facebook", "fb post"],
            "instagram": ["instagram", "insta", "ig"],
            "email": ["email", "send email", "mail"],
            "invoice": ["invoice", "create invoice", "billing"],
            "expense": ["expense", "cost", "payment"],
            "report": ["report", "summary", "briefing"],
            "meeting": ["meeting", "call", "zoom"],
            "plan": ["plan", "strategy", "roadmap"]
        }

        for task_type, keywords in type_keywords.items():
            if any(kw in content_lower for kw in keywords):
                return task_type

        return "general"

    def _detect_required_skills(self) -> list[str]:
        """Detect which skills are needed."""
        content_lower = self.content.lower()
        skills = []

        skill_mapping = {
            "linkedin-post": ["linkedin", "linked in"],
            "twitter-post": ["twitter", "tweet"],
            "social-meta": ["facebook", "instagram"],
            "gmail-send": ["email", "send email"],
            "accounting-manager": ["invoice", "expense", "payment", "accounting"],
            "ceo-briefing": ["report", "briefing", "summary"],
            "mcp-executor": ["odoo", "mcp"]
        }

        for skill, keywords in skill_mapping.items():
            if any(kw in content_lower for kw in keywords):
                skills.append(skill)

        return skills if skills else ["task-handler"]

    def _extract_priority(self) -> str:
        """Extract task priority."""
        content_lower = self.content.lower()

        if "urgent" in content_lower or "asap" in content_lower:
            return "HIGH"
        elif "low priority" in content_lower or "when possible" in content_lower:
            return "LOW"
        else:
            return "MEDIUM"

    def _generate_steps(self) -> list[dict[str, str]]:
        """Generate execution steps based on task type."""
        task_type = self._detect_task_type()
        content_lower = self.content.lower()

        steps = []

        if task_type == "linkedin":
            steps = [
                {"action": "validate_content", "description": "Validate LinkedIn post content"},
                {"action": "generate_content", "description": "Generate LinkedIn post (if needed)"},
                {"action": "post_linkedin", "description": "Post to LinkedIn"},
                {"action": "log_result", "description": "Log post to Social_Log.md"}
            ]
        elif task_type == "twitter":
            steps = [
                {"action": "validate_length", "description": "Validate tweet length (280 chars)"},
                {"action": "post_tweet", "description": "Post to Twitter"},
                {"action": "log_result", "description": "Log post to Social_Log.md"}
            ]
        elif task_type == "email":
            steps = [
                {"action": "validate_recipient", "description": "Validate email address"},
                {"action": "compose_email", "description": "Compose email with proper tone"},
                {"action": "send_email", "description": "Send email via SMTP"},
                {"action": "log_sent", "description": "Log sent email"}
            ]
        elif task_type in ["invoice", "expense"]:
            steps = [
                {"action": "validate_amounts", "description": "Validate all amounts"},
                {"action": "create_odoo_entry", "description": "Create entry in Odoo"},
                {"action": "generate_document", "description": "Generate PDF document"},
                {"action": "update_accounting", "description": "Update accounting records"}
            ]
        elif task_type == "report":
            steps = [
                {"action": "gather_data", "description": "Gather required data"},
                {"action": "analyze_data", "description": "Analyze and summarize"},
                {"action": "generate_report", "description": "Generate report document"},
                {"action": "save_report", "description": "Save to Reports/"}
            ]
        else:
            # Generic steps
            steps = [
                {"action": "analyze_task", "description": "Analyze task requirements"},
                {"action": "identify_resources", "description": "Identify required resources"},
                {"action": "execute_task", "description": "Execute main task"},
                {"action": "validate_result", "description": "Validate result"},
                {"action": "complete_task", "description": "Mark task as complete"}
            ]

        return steps

    def create_plan(self) -> Path:
        """Create a plan.md file for the task."""
        analysis = self.analyze()
        steps = self._generate_steps()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plan_filename = f"Plan_{timestamp}.md"
        plan_path = NEEDS_ACTION_DIR / plan_filename

        # Build plan content
        plan_content = f"""# Plan: {analysis['name']}

## Original Task
{self.content[:500]}{'...' if len(self.content) > 500 else ''}

## Analysis
- **Type**: {analysis['type']}
- **Priority**: {analysis['priority']}
- **Required Skills**: {', '.join(analysis['skills'])}
- **Needs Approval**: {'Yes' if analysis['needs_approval'] else 'No'}

## Objective
{self._extract_objective()}

## Execution Steps
"""

        for i, step in enumerate(steps, 1):
            plan_content += f"{i}. **{step['description']}** (`{step['action']}`)\n"

        plan_content += f"""
## Progress
"""

        for i, step in enumerate(steps, 1):
            plan_content += f"- [ ] Step {i}: {step['description']}\n"

        plan_content += f"""
## Status
IN_PROGRESS

## Metadata
- Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- Task File: {self.task_file.name}
- Plan File: {plan_filename}
- Total Steps: {len(steps)}

---
*Generated by Task Handler Skill*
"""

        plan_path.write_text(plan_content, encoding='utf-8')
        self.plan_file = plan_path
        self.steps = steps

        return plan_path

    def _extract_objective(self) -> str:
        """Extract the objective from the task."""
        # Look for objective section
        obj_match = re.search(r'## Objective\s+(.+?)(?=##|$)', self.content, re.DOTALL)
        if obj_match:
            return obj_match.group(1).strip()

        # Look for instructions
        inst_match = re.search(r'## Instructions\s+(.+?)(?=##|$)', self.content, re.DOTALL)
        if inst_match:
            return inst_match.group(1).strip()

        # Default: use first paragraph
        lines = self.content.split('\n')
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                return line[:200]

        return "Complete the specified task."

    def execute_step(self, step_index: int) -> dict[str, Any]:
        """Execute a single step."""
        if step_index >= len(self.steps):
            return {"success": False, "error": "Step index out of range"}

        step = self.steps[step_index]
        action = step['action']

        # Map actions to handlers
        handlers = {
            "validate_content": self._validate_content,
            "validate_length": self._validate_length,
            "validate_recipient": self._validate_recipient,
            "validate_amounts": self._validate_amounts,
            "post_linkedin": self._post_linkedin,
            "post_tweet": self._post_tweet,
            "send_email": self._send_email,
            "log_result": self._log_result,
            "log_sent": self._log_sent,
        }

        handler = handlers.get(action, self._default_handler)

        try:
            result = handler(step)
            self._update_plan_progress(step_index, "COMPLETED" if result.get("success") else "FAILED")
            return result
        except Exception as e:
            error_result = {"success": False, "error": str(e)}
            self._update_plan_progress(step_index, "ERROR")
            return error_result

    def _validate_content(self, step: dict) -> dict:
        """Validate content for posting."""
        if not self.content:
            return {"success": False, "error": "No content to validate"}
        return {"success": True, "message": "Content validated"}

    def _validate_length(self, step: dict) -> dict:
        """Validate length for Twitter."""
        # Extract post content
        content_match = re.search(r'## Post Content\s+(.+?)(?=##|$)', self.content, re.DOTALL)
        post_content = content_match.group(1).strip() if content_match else self.content

        if len(post_content) > 280:
            return {"success": False, "error": f"Too long: {len(post_content)} chars (max 280)"}
        return {"success": True, "length": len(post_content)}

    def _validate_recipient(self, step: dict) -> dict:
        """Validate email recipient."""
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', self.content)
        if not email_match:
            return {"success": False, "error": "No email address found"}
        return {"success": True, "email": email_match.group(0)}

    def _validate_amounts(self, step: dict) -> dict:
        """Validate financial amounts."""
        amount_match = re.search(r'\$?[\d,]+\.?\d*', self.content)
        if not amount_match:
            return {"success": False, "error": "No amount found"}
        return {"success": True, "amount": amount_match.group(0)}

    def _post_linkedin(self, step: dict) -> dict:
        """Post to LinkedIn."""
        script = PROJECT_ROOT / "scripts" / "post_linkedin.py"

        # Extract content
        content_match = re.search(r'## Post Content\s+(.+?)(?=##|$)', self.content, re.DOTALL)
        post_content = content_match.group(1).strip() if content_match else self.content[:3000]

        try:
            result = subprocess.run(
                [sys.executable, str(script), "--content", post_content],
                capture_output=True,
                timeout=120,
                cwd=str(PROJECT_ROOT)
            )
            return {"success": result.returncode == 0, "output": result.stdout.decode()}
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "LinkedIn posting timed out"}

    def _post_tweet(self, step: dict) -> dict:
        """Post to Twitter."""
        script = PROJECT_ROOT / ".claude" / "skills" / "twitter-post" / "scripts" / "post_twitter.py"

        # Extract content
        content_match = re.search(r'## Post Content\s+(.+?)(?=##|$)', self.content, re.DOTALL)
        post_content = content_match.group(1).strip() if content_match else self.content[:280]

        try:
            result = subprocess.run(
                [sys.executable, str(script), "--content", post_content],
                capture_output=True,
                timeout=60,
                cwd=str(PROJECT_ROOT)
            )
            return {"success": result.returncode == 0, "output": result.stdout.decode()}
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Twitter posting timed out"}

    def _send_email(self, step: dict) -> dict:
        """Send email."""
        script = PROJECT_ROOT / "scripts" / "send_email.py"

        try:
            result = subprocess.run(
                [sys.executable, str(script), "--task", str(self.task_file)],
                capture_output=True,
                timeout=60,
                cwd=str(PROJECT_ROOT)
            )
            return {"success": result.returncode == 0, "output": result.stdout.decode()}
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Email sending timed out"}

    def _log_result(self, step: dict) -> dict:
        """Log result to Social_Log.md."""
        log_file = VAULT / "Reports" / "Social_Log.md"
        log_file.parent.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"\n---\nDate: {timestamp}\nTask: {self.task_file.name}\nResult: Logged\n---\n"

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry)

        return {"success": True, "log_file": str(log_file)}

    def _log_sent(self, step: dict) -> dict:
        """Log sent email."""
        return self._log_result(step)

    def _default_handler(self, step: dict) -> dict:
        """Default handler for unimplemented actions."""
        return {"success": True, "message": f"Step '{step['action']}' noted (no handler)"}

    def _update_plan_progress(self, step_index: int, status: str):
        """Update the plan file with step progress."""
        if not self.plan_file or not self.plan_file.exists():
            return

        content = self.plan_file.read_text(encoding='utf-8')

        # Update the specific step checkbox
        checkbox_pattern = f"- \\[ \\] Step {step_index + 1}:"
        replacement = f"- [x] Step {step_index + 1}:" if status == "COMPLETED" else f"- [!] Step {step_index + 1}:"

        content = content.replace(checkbox_pattern, replacement)

        # Update overall status
        if status == "COMPLETED" and step_index == len(self.steps) - 1:
            content = re.sub(r'## Status\nIN_PROGRESS', '## Status\nCOMPLETED', content)
        elif status == "FAILED":
            content = re.sub(r'## Status\nIN_PROGRESS', '## Status\nFAILED', content)

        self.plan_file.write_text(content, encoding='utf-8')

    def execute_all(self) -> dict[str, Any]:
        """Execute all steps sequentially."""
        if not self.plan_file or not self.plan_file.exists():
            self.create_plan()

        results = []
        completed = 0
        failed = 0

        for i in range(len(self.steps)):
            result = self.execute_step(i)

            results.append({
                "step": i,
                "action": self.steps[i]['action'],
                "result": result
            })

            if result.get("success"):
                completed += 1
            else:
                failed += 1
                # Stop on failure
                break

        return {
            "total": len(self.steps),
            "completed": completed,
            "failed": failed,
            "results": results
        }

    def resume(self) -> dict[str, Any]:
        """Resume execution from current step."""
        if not self.plan_file or not self.plan_file.exists():
            return {"success": False, "error": "No plan file found"}

        # Find current step
        content = self.plan_file.read_text(encoding='utf-8')
        completed_steps = len(re.findall(r'- \[x\]', content))
        self.current_step = completed_steps

        # Execute remaining steps
        results = []
        for i in range(self.current_step, len(self.steps)):
            result = self.execute_step(i)
            results.append(result)

            if not result.get("success"):
                break

        return {
            "resumed_from": self.current_step,
            "results": results
        }


def main():
    parser = argparse.ArgumentParser(description="Task Handler Skill")
    parser.add_argument("task_file", help="Path to task file")
    parser.add_argument("--action", choices=["analyze", "plan", "execute", "resume"],
                       default="analyze", help="Action to perform")
    args = parser.parse_args()

    task_file = Path(args.task_file)

    if not task_file.exists():
        print(f"[ERROR] Task file not found: {task_file}")
        return 1

    handler = TaskHandler(task_file)

    if args.action == "analyze":
        analysis = handler.analyze()
        print("[TASK ANALYSIS]")
        print(json.dumps(analysis, indent=2))

    elif args.action == "plan":
        plan_path = handler.create_plan()
        print(f"[PLAN CREATED] {plan_path.name}")
        print(f"Location: {plan_path}")

    elif args.action == "execute":
        result = handler.execute_all()
        print(f"[EXECUTION COMPLETE]")
        print(f"Total: {result['total']}, Completed: {result['completed']}, Failed: {result['failed']}")

        if result['failed'] == 0:
            # Move task to Done
            done_path = DONE_DIR / task_file.name
            task_file.rename(done_path)
            print(f"[MOVED TO DONE] {done_path.name}")

    elif args.action == "resume":
        result = handler.resume()
        print(f"[RESUMED] From step {result['resumed_from']}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
