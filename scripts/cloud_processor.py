#!/usr/bin/env python3
"""
Cloud Work-Zone Processor - For Cloud VM Deployment

RESPONSIBILITIES:
- Email triage
- Draft email replies
- Draft social media posts
- Generate approval files only (NO final actions)

This script runs on the cloud VM and processes incoming tasks
by creating drafts and moving them to Pending_Approval for local review.
"""

import os
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

# Load environment variables
ENV_FILE = Path(__file__).parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent

# Work-Zone Paths
NEEDS_ACTION_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Needs_Action"
PENDING_APPROVAL_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Pending_Approval"
IN_PROGRESS_CLOUD = PROJECT_ROOT / "AI_Employee_Vault" / "In_Progress" / "cloud"

LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "cloud_processor.log"

# Work-Zone Mode
WORK_ZONE = "CLOUD"  # This is the cloud processor


class CloudWorkZoneProcessor:
    """Cloud Work-Zone Processor - Handles cloud-only tasks."""

    def __init__(self):
        self.log_dir = LOG_DIR
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def log(self, message: str, level: str = "INFO"):
        """Log message to file."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] [CLOUD] {message}"

        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry + '\n')

        print(log_entry)

    def process_task(self, task_file: Path) -> Dict[str, Any]:
        """Process a single task file."""
        self.log(f"Processing task: {task_file.name}")

        try:
            content = task_file.read_text(encoding='utf-8')
            task_type = self._detect_task_type(task_file, content)

            if task_type == "email":
                return self._process_email_task(task_file, content)
            elif task_type == "social":
                return self._process_social_task(task_file, content)
            else:
                return self._process_general_task(task_file, content)

        except Exception as e:
            self.log(f"Error processing {task_file.name}: {e}", "ERROR")
            return {"success": False, "error": str(e)}

    def _detect_task_type(self, task_file: Path, content: str) -> str:
        """Detect task type from file location and content."""
        # Check by directory first
        if "email" in task_file.parts:
            return "email"
        elif "social" in task_file.parts:
            return "social"

        # Detect by content
        content_lower = content.lower()

        if any(kw in content_lower for kw in ["email", "send email", "reply to", "gmail"]):
            return "email"
        elif any(kw in content_lower for kw in ["linkedin", "twitter", "facebook", "instagram", "post", "social"]):
            return "social"

        return "general"

    def _process_email_task(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Process email task - create draft reply."""
        self.log("Processing email task")

        # Extract task details
        subject = self._extract_field(content, "subject")
        recipient = self._extract_field(content, "to|recipient|from")
        context = self._extract_email_context(content)

        # Create draft email
        draft_email = self._create_email_draft(subject, recipient, context)

        # Create approval request
        approval_file = self._create_approval_request(
            task_file.name,
            "email",
            {"subject": subject, "recipient": recipient, "draft": draft_email}
        )

        # Move task to Pending_Approval/email
        target_dir = PENDING_APPROVAL_DIR / "email"
        target_dir.mkdir(parents=True, exist_ok=True)

        target_file = target_dir / task_file.name
        task_file.rename(target_file)

        self.log(f"Email task moved to Pending_Approval: {target_file.name}")

        return {
            "success": True,
            "action": "draft_created",
            "type": "email",
            "target": str(target_file),
            "approval_file": str(approval_file)
        }

    def _process_social_task(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Process social media task - create draft post."""
        self.log("Processing social media task")

        # Extract platform
        platform = self._extract_field(content, "platform|linkedin|twitter|facebook|instagram")

        # Create draft post
        draft_post = self._create_social_draft(platform, content)

        # Create approval request
        approval_file = self._create_approval_request(
            task_file.name,
            "social",
            {"platform": platform, "draft": draft_post}
        )

        # Move task to Pending_Approval/social
        target_dir = PENDING_APPROVAL_DIR / "social"
        target_dir.mkdir(parents=True, exist_ok=True)

        target_file = target_dir / task_file.name
        task_file.rename(target_file)

        self.log(f"Social task moved to Pending_Approval: {target_file.name}")

        return {
            "success": True,
            "action": "draft_created",
            "type": "social",
            "platform": platform,
            "target": str(target_file),
            "approval_file": str(approval_file)
        }

    def _process_general_task(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Process general task - analyze and create plan."""
        self.log("Processing general task")

        # Create analysis/draft
        analysis = self._analyze_task(content)

        # Create approval request
        approval_file = self._create_approval_request(
            task_file.name,
            "general",
            {"analysis": analysis}
        )

        # Move to appropriate pending folder based on analysis
        if "email" in analysis.lower():
            target_dir = PENDING_APPROVAL_DIR / "email"
        elif "social" in analysis.lower() or "post" in analysis.lower():
            target_dir = PENDING_APPROVAL_DIR / "social"
        else:
            target_dir = PENDING_APPROVAL_DIR / "email"  # Default

        target_dir.mkdir(parents=True, exist_ok=True)
        target_file = target_dir / task_file.name
        task_file.rename(target_file)

        self.log(f"General task moved to Pending_Approval: {target_file.name}")

        return {
            "success": True,
            "action": "draft_created",
            "type": "general",
            "target": str(target_file),
            "approval_file": str(approval_file)
        }

    def _extract_field(self, content: str, pattern: str) -> str:
        """Extract a field from content using regex pattern."""
        import re

        patterns = pattern.split('|')
        for pat in patterns:
            match = re.search(rf'{pat}:\s*(.+)', content, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return "Unknown"

    def _extract_email_context(self, content: str) -> str:
        """Extract email context/reply content."""
        import re

        # Look for reply/answer sections
        if "## Reply" in content:
            parts = content.split("## Reply")
            if len(parts) > 1:
                return parts[1].strip()

        if "## Response" in content:
            parts = content.split("## Response")
            if len(parts) > 1:
                return parts[1].strip()

        # Get main content after headers
        lines = content.split('\n')
        context_lines = []
        in_context = False

        for line in lines:
            if in_context or line.startswith('#') or line.startswith('>'):
                if '##' in line and line != '## Reply':
                    in_context = False
                    continue
                in_context = True
                context_lines.append(line)

        return '\n'.join(context_lines[:50])  # Limit to 50 lines

    def _create_email_draft(self, subject: str, recipient: str, context: str) -> str:
        """Create a draft email reply."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        draft = f"""# Email Draft - Cloud Generated

**Generated:** {timestamp}
**To:** {recipient}
**Subject:** {subject}

---

## Draft Reply

{context}

---

## Cloud Notes
This is a draft email generated by the cloud AI Employee.
It has NOT been sent yet. Review and approve before final sending.

**Next Steps:**
1. Review the draft content above
2. Edit if needed
3. Approve for final sending (local system)
"""

        return draft

    def _create_social_draft(self, platform: str, content: str) -> str:
        """Create a draft social media post."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Extract post content
        post_content = content
        if "## Post Content" in content:
            parts = content.split("## Post Content")
            post_content = parts[1].split("##")[0].strip() if len(parts) > 1 else content

        draft = f"""# Social Media Draft - Cloud Generated

**Platform:** {platform.upper()}
**Generated:** {timestamp}

---

## Draft Post

{post_content}

---

## Cloud Notes
This is a draft {platform} post generated by the cloud AI Employee.
It has NOT been posted yet. Review and approve before final posting.

**Next Steps:**
1. Review the draft content
2. Edit if needed
3. Approve for final posting (local system)
"""

        return draft

    def _analyze_task(self, content: str) -> str:
        """Analyze a general task and provide analysis."""
        lines = content.split('\n')

        # Extract main content
        main_content = []
        for line in lines:
            if not line.startswith('#') and line.strip():
                main_content.append(line)

        content_preview = '\n'.join(main_content[:20])

        return f"""Task Analysis

**Original Task:** {content_preview[:200]}...

**Cloud Assessment:**
This task requires human review before execution.

**Recommendation:**
Review the task content and determine the appropriate action type (email/social/other).
"""

    def _create_approval_request(self, task_name: str, task_type: str,
                                   details: Dict[str, Any]) -> Path:
        """Create an approval request file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        approval_filename = f"approval_{task_type}_{timestamp}.md"
        approval_file = PENDING_APPROVAL_DIR / approval_filename

        approval_content = f"""# Approval Request - {task_type.upper()}

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Generated By:** Cloud Work-Zone
**Task File:** {task_name}
**Task Type:** {task_type}

---

## Draft Content

```
{details.get('draft', details.get('analysis', 'No draft available'))}
```

---

## Approval Required

This task requires local approval before final execution.

**Cloud Tasks:** Draft generation only
**Local Tasks:** Final sending/posting/payment

---

## Review Checklist

- [ ] Content is accurate
- [ ] Tone is appropriate
- [ ] No sensitive information
- [ ] Ready for final execution

---

## Decision

**To approve and execute:** Move this file to /Approved/ directory
**To reject:** Move this file to /Errors/ directory

---

*Work-Zone: CLOUD → LOCAL transition*
"""

        approval_file.write_text(approval_content, encoding='utf-8')

        self.log(f"Approval request created: {approval_filename}")

        return approval_file

    def scan_needs_action(self) -> Dict[str, int]:
        """Scan Needs_Action directory for tasks to process."""
        self.log("Scanning Needs_Action directory...")

        results = {
            "email": 0,
            "social": 0,
            "general": 0,
            "total": 0
        }

        # Scan email tasks
        email_dir = NEEDS_ACTION_DIR / "email"
        if email_dir.exists():
            for task_file in email_dir.glob("*.md"):
                result = self.process_task(task_file)
                if result.get("success"):
                    results["email"] += 1
                    results["total"] += 1

        # Scan social tasks
        social_dir = NEEDS_ACTION_DIR / "social"
        if social_dir.exists():
            for task_file in social_dir.glob("*.md"):
                result = self.process_task(task_file)
                if result.get("success"):
                    results["social"] += 1
                    results["total"] += 1

        # Scan root Needs_Action for general tasks
        for task_file in NEEDS_ACTION_DIR.glob("*.md"):
            if task_file.is_file():
                result = self.process_task(task_file)
                if result.get("success"):
                    results["general"] += 1
                    results["total"] += 1

        self.log(f"Scan complete: {results}")

        return results


def main():
    """Main entry point for cloud processor."""
    parser = argparse.ArgumentParser(
        description="Cloud Work-Zone Processor - Handles cloud-only tasks"
    )
    parser.add_argument("--scan", action="store_true", help="Scan and process Needs_Action")
    parser.add_argument("--task", help="Process specific task file")
    parser.add_argument("--status", action="store_true", help="Show cloud status")
    args = parser.parse_args()

    processor = CloudWorkZoneProcessor()

    if args.status:
        print("=" * 50)
        print("CLOUD WORK-ZONE STATUS")
        print("=" * 50)
        print(f"Work Zone: {WORK_ZONE}")
        print(f"Needs_Action: {NEEDS_ACTION_DIR}")
        print(f"Pending_Approval: {PENDING_APPROVAL_DIR}")
        print(f"In_Progress/cloud: {IN_PROGRESS_CLOUD}")

        # Count pending items
        pending_email = len(list((PENDING_APPROVAL_DIR / "email").glob("*.md"))) if (PENDING_APPROVAL_DIR / "email").exists() else 0
        pending_social = len(list((PENDING_APPROVAL_DIR / "social").glob("*.md"))) if (PENDING_APPROVAL_DIR / "social").exists() else 0
        pending_total = pending_email + pending_social

        print(f"\nPending Approval:")
        print(f"  Email: {pending_email}")
        print(f"  Social: {pending_social}")
        print(f"  Total: {pending_total}")

    elif args.task:
        task_file = Path(args.task)
        if task_file.exists():
            result = processor.process_task(task_file)
            print(json.dumps(result, indent=2))
        else:
            print(f"Task file not found: {args.task}")

    elif args.scan:
        results = processor.scan_needs_action()
        print("\nScan Results:")
        print(json.dumps(results, indent=2))

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
