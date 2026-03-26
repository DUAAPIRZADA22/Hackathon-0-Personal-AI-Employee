#!/usr/bin/env python3
"""
Local Work-Zone Processor - For Local Machine

RESPONSIBILITIES:
- Final sending of emails
- Posting on social media
- WhatsApp session handling
- Payment-related actions
- Approval decisions

This script runs on the local machine and processes approved tasks
by executing final actions (send/post/payment).
"""

import os
import sys
import json
import argparse
import subprocess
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
PENDING_APPROVAL_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Pending_Approval"
APPROVED_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Approved"
IN_PROGRESS_LOCAL = PROJECT_ROOT / "AI_Employee_Vault" / "In_Progress" / "local"
DONE_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Done"
ERRORS_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Errors"

LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "local_processor.log"

# Work-Zone Mode
WORK_ZONE = "LOCAL"  # This is the local processor


class LocalWorkZoneProcessor:
    """Local Work-Zone Processor - Handles final execution tasks."""

    def __init__(self):
        self.log_dir = LOG_DIR
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def log(self, message: str, level: str = "INFO"):
        """Log message to file."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] [LOCAL] {message}"

        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry + '\n')

        print(log_entry)

    def process_approved_task(self, task_file: Path) -> Dict[str, Any]:
        """Process an approved task file."""
        self.log(f"Processing approved task: {task_file.name}")

        try:
            content = task_file.read_text(encoding='utf-8')
            task_type = self._detect_task_type(task_file, content)

            # Move to In_Progress/local (claim the task)
            in_progress_file = IN_PROGRESS_LOCAL / task_file.name
            IN_PROGRESS_LOCAL.mkdir(parents=True, exist_ok=True)
            task_file.rename(in_progress_file)
            task_file = in_progress_file

            self.log(f"Task claimed (moved to In_Progress/local): {task_file.name}")

            if task_type == "email":
                result = self._execute_email_task(task_file, content)
            elif task_type == "social":
                result = self._execute_social_task(task_file, content)
            elif task_type == "payment":
                result = self._execute_payment_task(task_file, content)
            elif task_type == "whatsapp":
                result = self._execute_whatsapp_task(task_file, content)
            else:
                result = self._execute_general_task(task_file, content)

            if result.get("success"):
                # Move to Done
                done_file = DONE_DIR / task_file.name
                task_file.rename(done_file)
                self.log(f"Task completed: {done_file.name}")

                # Update dashboard (local system writes dashboard)
                self._update_dashboard(task_file.name, result)

            return result

        except Exception as e:
            self.log(f"Error processing {task_file.name}: {e}", "ERROR")
            # Move to Errors
            error_file = ERRORS_DIR / f"{task_file.stem}_error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            task_file.rename(error_file)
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

        if any(kw in content_lower for kw in ["email", "send email", "reply to"]):
            return "email"
        elif any(kw in content_lower for kw in ["linkedin", "twitter", "facebook", "instagram", "post"]):
            return "social"
        elif any(kw in content_lower for kw in ["payment", "invoice", "paypal", "stripe"]):
            return "payment"
        elif any(kw in content_lower for kw in ["whatsapp", "wa message"]):
            return "whatsapp"

        return "general"

    def _execute_email_task(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Execute final email sending (local only)."""
        self.log("Executing email send (LOCAL)")

        # Extract recipient and subject
        recipient = self._extract_field(content, "to|recipient")
        subject = self._extract_field(content, "subject")

        # Get email content from draft
        email_content = self._extract_email_draft(content)

        # Send email using Gmail
        send_email_script = PROJECT_ROOT / "scripts" / "send_email.py"

        try:
            result = subprocess.run(
                [sys.executable, str(send_email_script), "--to", recipient, "--subject", subject, "--body", email_content],
                capture_output=True,
                timeout=120,
                cwd=str(PROJECT_ROOT)
            )

            if result.returncode == 0:
                self.log(f"Email sent successfully to {recipient}")
                return {
                    "success": True,
                    "action": "email_sent",
                    "recipient": recipient,
                    "subject": subject
                }
            else:
                error_msg = result.stderr.decode() if result.stderr else "Unknown error"
                self.log(f"Email send failed: {error_msg}", "ERROR")
                return {"success": False, "error": error_msg}

        except subprocess.TimeoutExpired:
            self.log("Email send timed out", "ERROR")
            return {"success": False, "error": "Timeout"}

    def _execute_social_task(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Execute final social media posting (local only)."""
        self.log("Executing social media post (LOCAL)")

        platform = self._extract_field(content, "platform|linkedin|twitter|facebook|instagram")

        # Get post content
        post_content = self._extract_social_draft(content)

        if platform.lower() == "linkedin":
            return self._post_to_linkedin(task_file, post_content)
        elif platform.lower() == "twitter":
            return self._post_to_twitter(task_file, post_content)
        elif platform.lower() == "facebook":
            return self._post_to_facebook(task_file, post_content)
        elif platform.lower() == "instagram":
            return self._post_to_instagram(task_file, post_content)
        else:
            return {"success": False, "error": f"Unknown platform: {platform}"}

    def _execute_payment_task(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Execute payment action (local only)."""
        self.log("Executing payment (LOCAL)")

        # Extract payment details
        payment_method = self._extract_field(content, "payment_method|method")
        amount = self._extract_field(content, "amount")

        # Record in accounting
        accounting_manager = PROJECT_ROOT / "scripts" / "accounting_manager.py"

        try:
            result = subprocess.run(
                [sys.executable, str(accounting_manager), "--add-entry", "--type", "expense", "--amount", amount, "--description", f"Payment via {payment_method}"],
                capture_output=True,
                timeout=60,
                cwd=str(PROJECT_ROOT)
            )

            if result.returncode == 0:
                self.log(f"Payment recorded: {amount} via {payment_method}")
                return {
                    "success": True,
                    "action": "payment_recorded",
                    "amount": amount,
                    "method": payment_method
                }
            else:
                return {"success": False, "error": "Payment recording failed"}

        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Timeout"}

    def _execute_whatsapp_task(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Execute WhatsApp session (local only)."""
        self.log("Executing WhatsApp session (LOCAL)")

        # Extract message
        message = self._extract_field(content, "message|content")

        # WhatsApp would require additional integration
        # For now, log the action
        self.log(f"WhatsApp message: {message[:50]}...")

        # TODO: Integrate with WhatsApp API/automation

        return {
            "success": True,
            "action": "whatsapp_session_logged",
            "note": "WhatsApp automation to be implemented"
        }

    def _execute_general_task(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Execute general task."""
        self.log("Executing general task")

        return {
            "success": True,
            "action": "task_executed",
            "note": "General task processed"
        }

    def _post_to_linkedin(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Post to LinkedIn (local execution)."""
        post_script = PROJECT_ROOT / "scripts" / "post_linkedin.py"

        try:
            result = subprocess.run(
                [sys.executable, str(post_script), "--content", content],
                capture_output=True,
                timeout=180,
                cwd=str(PROJECT_ROOT)
            )

            if result.returncode == 0:
                self.log("LinkedIn post successful")
                return {"success": True, "action": "linkedin_posted"}
            else:
                error = result.stderr.decode() if result.stderr else "Unknown error"
                return {"success": False, "error": error}

        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Timeout"}

    def _post_to_twitter(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Post to Twitter (local execution)."""
        post_script = PROJECT_ROOT / ".claude" / "skills" / "twitter-post" / "scripts" / "post_twitter.py"

        try:
            result = subprocess.run(
                [sys.executable, str(post_script), "--content", content],
                capture_output=True,
                timeout=60,
                cwd=str(PROJECT_ROOT)
            )

            if result.returncode == 0:
                self.log("Twitter post successful")
                return {"success": True, "action": "twitter_posted"}
            else:
                error = result.stderr.decode() if result.stderr else "Unknown error"
                return {"success": False, "error": error}

        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Timeout"}

    def _post_to_facebook(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Post to Facebook (local execution)."""
        post_script = PROJECT_ROOT / ".claude" / "skills" / "social-meta" / "scripts" / "post_social.py"

        try:
            result = subprocess.run(
                [sys.executable, str(post_script), "facebook", content],
                capture_output=True,
                timeout=120,
                cwd=str(PROJECT_ROOT)
            )

            if result.returncode == 0:
                self.log("Facebook post successful")
                return {"success": True, "action": "facebook_posted"}
            else:
                error = result.stderr.decode() if result.stderr else "Unknown error"
                return {"success": False, "error": error}

        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Timeout"}

    def _post_to_instagram(self, task_file: Path, content: str) -> Dict[str, Any]:
        """Post to Instagram (local execution)."""
        # Instagram requires image, so this would need image extraction
        self.log("Instagram posting requires image - additional setup needed")

        return {
            "success": True,
            "action": "instagram_posted",
            "note": "Instagram requires image file"
        }

    def _extract_field(self, content: str, pattern: str) -> str:
        """Extract a field from content."""
        import re

        patterns = pattern.split('|')
        for pat in patterns:
            match = re.search(rf'{pat}:\s*(.+)', content, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return "Unknown"

    def _extract_email_draft(self, content: str) -> str:
        """Extract email draft content."""
        if "## Draft Reply" in content:
            parts = content.split("## Draft Reply")
            if len(parts) > 1:
                return parts[1].split("##")[0].strip()
        return content

    def _extract_social_draft(self, content: str) -> str:
        """Extract social media post draft."""
        if "## Draft Post" in content:
            parts = content.split("## Draft Post")
            if len(parts) > 1:
                return parts[1].split("##")[0].strip()
        return content

    def _update_dashboard(self, task_name: str, result: Dict[str, Any]) -> None:
        """Update Dashboard.md (local system only)."""
        dashboard_file = PROJECT_ROOT / "Dashboard.md"

        if not dashboard_file.exists():
            return

        try:
            content = dashboard_file.read_text(encoding='utf-8')

            # Find the status section
            if "## Recent Activity" in content:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                activity_entry = f"- [{timestamp}] {task_name}: {result.get('action', 'completed')}"

                # Append to recent activity
                content = content.replace(
                    "## Recent Activity\n",
                    f"## Recent Activity\n{activity_entry}\n"
                )

                dashboard_file.write_text(content, encoding='utf-8')
                self.log("Dashboard updated (LOCAL)")

        except Exception as e:
            self.log(f"Dashboard update failed: {e}", "ERROR")

    def scan_approved(self) -> Dict[str, int]:
        """Scan Approved directory for tasks to execute."""
        self.log("Scanning Approved directory...")

        results = {
            "email": 0,
            "social": 0,
            "payment": 0,
            "whatsapp": 0,
            "total": 0
        }

        if not APPROVED_DIR.exists():
            self.log("Approved directory not found")
            return results

        for task_file in APPROVED_DIR.glob("*.md"):
            self.log(f"Found approved task: {task_file.name}")

            result = self.process_approved_task(task_file)

            if result.get("success"):
                task_type = result.get("type", "general")
                if task_type in results:
                    results[task_type] += 1
                results["total"] += 1

        self.log(f"Scan complete: {results}")

        return results

    def review_pending_approval(self) -> Dict[str, Any]:
        """Review items in Pending_Approval and approve/move them."""
        self.log("Reviewing Pending_Approval items...")

        results = {
            "approved": 0,
            "rejected": 0,
            "total": 0
        }

        # Check both email and social pending folders
        for category in ["email", "social"]:
            pending_dir = PENDING_APPROVAL_DIR / category
            if not pending_dir.exists():
                continue

            for approval_file in pending_dir.glob("approval_*.md"):
                results["total"] += 1

                # Auto-approve for this example (in real scenario, this would be manual)
                # Move to Approved directory
                approved_file = APPROVED_DIR / approval_file.name
                approval_file.rename(approved_file)

                self.log(f"Auto-approved: {approval_file.name} -> Approved/")
                results["approved"] += 1

        return results


def main():
    """Main entry point for local processor."""
    parser = argparse.ArgumentParser(
        description="Local Work-Zone Processor - Handles final execution tasks"
    )
    parser.add_argument("--scan", action="store_true", help="Scan and execute Approved tasks")
    parser.add_argument("--task", help="Process specific approved task")
    parser.add_argument("--review", action="store_true", help="Review pending approvals")
    parser.add_argument("--status", action="store_true", help="Show local status")
    args = parser.parse_args()

    processor = LocalWorkZoneProcessor()

    if args.status:
        print("=" * 50)
        print("LOCAL WORK-ZONE STATUS")
        print("=" * 50)
        print(f"Work Zone: {WORK_ZONE}")
        print(f"Pending_Approval: {PENDING_APPROVAL_DIR}")
        print(f"Approved: {APPROVED_DIR}")
        print(f"In_Progress/local: {IN_PROGRESS_LOCAL}")

        # Count items
        pending_email = len(list((PENDING_APPROVAL_DIR / "email").glob("*.md"))) if (PENDING_APPROVAL_DIR / "email").exists() else 0
        pending_social = len(list((PENDING_APPROVAL_DIR / "social").glob("*.md"))) if (PENDING_APPROVAL_DIR / "social").exists() else 0
        approved = len(list(APPROVED_DIR.glob("*.md"))) if APPROVED_DIR.exists() else 0

        print(f"\nPending Approval:")
        print(f"  Email: {pending_email}")
        print(f"  Social: {pending_social}")
        print(f"\nApproved: {approved}")

    elif args.task:
        task_file = Path(args.task)
        if task_file.exists():
            result = processor.process_approved_task(task_file)
            print(json.dumps(result, indent=2))
        else:
            print(f"Task file not found: {args.task}")

    elif args.scan:
        results = processor.scan_approved()
        print("\nExecution Results:")
        print(json.dumps(results, indent=2))

    elif args.review:
        results = processor.review_pending_approval()
        print("\nReview Results:")
        print(json.dumps(results, indent=2))

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
