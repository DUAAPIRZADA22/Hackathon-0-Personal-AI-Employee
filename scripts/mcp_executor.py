#!/usr/bin/env python3
"""
MCP Executor - Execute external actions with human-in-the-loop approval.

Usage:
    python scripts/mcp_executor.py --action gmail_send --to "user@example.com" --subject "Hello" --body "Message"
    python scripts/mcp_executor.py --action linkedin_post --content "Post content"
"""

import os
import sys
import json
import time
import argparse
import logging
from datetime import datetime
from pathlib import Path
import subprocess

# ============ CONFIGURATION ============
VAULT_BASE = "AI_Employee_Vault"
APPROVAL_DIR = f"{VAULT_BASE}/Needs_Approval"
LOG_PATH = "logs/actions.log"
APPROVAL_CHECK_INTERVAL = 5  # seconds
APPROVAL_TIMEOUT = 3600  # 1 hour max wait
# =======================================


def setup_logging():
    """Configure logging to file."""
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(LOG_PATH, encoding='utf-8'),
        ]
    )
    return logging.getLogger(__name__)


def get_approval_file(action_name, params):
    """Get approval file path for an action."""
    approval_dir = Path(APPROVAL_DIR)
    approval_dir.mkdir(parents=True, exist_ok=True)

    # Create unique filename based on action and timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return approval_dir / f"approval_{action_name}_{timestamp}.md"


def check_approval_status(approval_file):
    """Check the status of an approval file."""
    if not approval_file.exists():
        return "NOT_FOUND"

    try:
        content = approval_file.read_text(encoding='utf-8')

        if "Status: APPROVED" in content:
            return "APPROVED"
        elif "Status: REJECTED" in content or "Status: DENIED" in content:
            return "REJECTED"
        else:
            return "PENDING"
    except Exception:
        return "ERROR"


def wait_for_approval(action_name, params, approval_file):
    """Wait for human approval."""
    logger.info(f"APPROVAL_WAITING | {action_name} | File: {approval_file.name}")

    start_time = time.time()

    while time.time() - start_time < APPROVAL_TIMEOUT:
        status = check_approval_status(approval_file)

        if status == "APPROVED":
            logger.info(f"APPROVAL_GRANTED | {action_name}")
            return True
        elif status == "REJECTED":
            logger.info(f"APPROVAL_REJECTED | {action_name}")
            return False

        time.sleep(APPROVAL_CHECK_INTERVAL)

    logger.error(f"APPROVAL_TIMEOUT | {action_name}")
    return False


def ensure_approval(action_name, params):
    """Ensure approval exists for an action before execution."""
    approval_dir = Path(APPROVAL_DIR)

    # Check for existing approval files for this action type
    existing_approvals = list(approval_dir.glob(f"approval_{action_name}_*.md"))

    for approval_file in existing_approvals:
        status = check_approval_status(approval_file)
        if status == "APPROVED":
            logger.info(f"APPROVAL_EXISTS | {action_name} | Already approved")
            return approval_file, True
        elif status == "PENDING":
            logger.info(f"APPROVAL_PENDING | {action_name} | Waiting on existing approval")
            return approval_file, wait_for_approval(action_name, params, approval_file)

    # No existing approval - create new request
    approval_file = get_approval_file(action_name, params)

    # Build approval content
    param_str = "\n".join([f"  {k}: {v}" for k, v in params.items()])

    content = f"""# Approval Request

Action: {action_name}
Timestamp: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Status: PENDING

## Parameters
{param_str}

---
To APPROVE: Change Status above to: APPROVED
To REJECT: Change Status above to: REJECTED
---
"""

    try:
        approval_file.write_text(content, encoding='utf-8')
        logger.info(f"APPROVAL_REQUESTED | {action_name} | File: {approval_file.name}")
        return approval_file, wait_for_approval(action_name, params, approval_file)
    except Exception as e:
        logger.error(f"APPROVAL_CREATE_FAILED | {action_name} | {e}")
        return None, False


def execute_gmail_send(params):
    """Execute gmail_send action."""
    script_path = Path(".claude/skills/gmail-send/scripts/send_email.py")

    if not script_path.exists():
        logger.error(f"SCRIPT_NOT_FOUND | {script_path}")
        return False

    try:
        cmd = [
            sys.executable,
            str(script_path),
            "--to", params["to"],
            "--subject", params["subject"],
            "--body", params["body"]
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

        if result.stdout.strip() == "EMAIL_SENT":
            logger.info(f"ACTION_SUCCESS | gmail_send | To: {params['to']}")
            return True
        else:
            logger.error(f"ACTION_FAILED | gmail_send | {result.stdout.strip() or result.stderr.strip()}")
            return False

    except subprocess.TimeoutExpired:
        logger.error("ACTION_TIMEOUT | gmail_send")
        return False
    except Exception as e:
        logger.error(f"ACTION_ERROR | gmail_send | {e}")
        return False


def execute_linkedin_post(params):
    """Execute linkedin_post action."""
    script_path = Path(".claude/skills/linkedin-post/scripts/post_linkedin.py")

    if not script_path.exists():
        logger.error(f"SCRIPT_NOT_FOUND | {script_path}")
        return False

    try:
        cmd = [
            sys.executable,
            str(script_path),
            "--content", params["content"]
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        if result.stdout.strip() == "POST_SUCCESS":
            logger.info(f"ACTION_SUCCESS | linkedin_post")
            return True
        else:
            logger.error(f"ACTION_FAILED | linkedin_post | {result.stdout.strip() or result.stderr.strip()}")
            return False

    except subprocess.TimeoutExpired:
        logger.error("ACTION_TIMEOUT | linkedin_post")
        return False
    except Exception as e:
        logger.error(f"ACTION_ERROR | linkedin_post | {e}")
        return False


def execute_action(action_name, params):
    """Execute an action by name."""
    logger.info(f"ACTION_REQUESTED | {action_name}")

    # Check environment variables
    if action_name == "gmail_send":
        if not os.environ.get("EMAIL_ADDRESS") or not os.environ.get("EMAIL_PASSWORD"):
            print("ERROR: EMAIL_ADDRESS and EMAIL_PASSWORD environment variables required")
            logger.error("MISSING_CREDENTIALS | gmail_send")
            return False
    elif action_name == "linkedin_post":
        if not os.environ.get("LINKEDIN_EMAIL") or not os.environ.get("LINKEDIN_PASSWORD"):
            print("ERROR: LINKEDIN_EMAIL and LINKEDIN_PASSWORD environment variables required")
            logger.error("MISSING_CREDENTIALS | linkedin_post")
            return False

    # Ensure approval
    _, approved = ensure_approval(action_name, params)

    if not approved:
        print(f"ERROR: Action not approved: {action_name}")
        return False

    # Execute action
    if action_name == "gmail_send":
        return execute_gmail_send(params)
    elif action_name == "linkedin_post":
        return execute_linkedin_post(params)
    else:
        logger.error(f"UNKNOWN_ACTION | {action_name}")
        return False


def main():
    """Main entry point."""
    global logger
    logger = setup_logging()

    parser = argparse.ArgumentParser(description="MCP Executor - Execute actions with approval")
    parser.add_argument("--action", required=True, choices=["gmail_send", "linkedin_post"],
                        help="Action to execute")

    # Gmail parameters
    parser.add_argument("--to", help="Recipient email (for gmail_send)")
    parser.add_argument("--subject", help="Email subject (for gmail_send)")
    parser.add_argument("--body", help="Email body (for gmail_send)")

    # LinkedIn parameters
    parser.add_argument("--content", help="Post content (for linkedin_post)")

    args = parser.parse_args()

    # Build parameters dict
    params = {}

    if args.action == "gmail_send":
        if not args.to or not args.subject or not args.body:
            print("ERROR: gmail_send requires --to, --subject, and --body")
            sys.exit(1)
        params = {"to": args.to, "subject": args.subject, "body": args.body}

    elif args.action == "linkedin_post":
        if not args.content:
            print("ERROR: linkedin_post requires --content")
            sys.exit(1)
        params = {"content": args.content}

    # Execute action
    success = execute_action(args.action, params)

    if success:
        print(f"SUCCESS: {args.action} completed")
        sys.exit(0)
    else:
        print(f"FAILED: {args.action} failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
