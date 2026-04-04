#!/usr/bin/env python3
"""
Test Cloud/Local Handoff Flow - Platinum Tier

This script tests the complete Cloud/Local work-zone handoff:
1. Create test task in Needs_Action/
2. Run cloud processor (should create draft, move to Pending_Approval)
3. Approve task (move to Approved/)
4. Run local processor (should execute, move to Done)

USAGE:
    python test_cloud_local_handoff.py --email
    python test_cloud_local_handoff.py --social
    python test_cloud_local_handoff.py --full
"""

import os
import sys
import json
import shutil
import argparse
from datetime import datetime
from pathlib import Path

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
NEEDS_ACTION_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Needs_Action"
PENDING_APPROVAL_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Pending_Approval"
APPROVED_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Approved"
DONE_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Done"

# Colors for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(60)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}\n")

def print_step(step, text):
    print(f"{Colors.OKCYAN}[STEP {step}] {Colors.BOLD}{text}{Colors.ENDC}")

def print_success(text):
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")

def print_error(text):
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")

def print_info(text):
    print(f"  {text}")

def create_test_email_task():
    """Create a test email task in Needs_Action."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"test_email_{timestamp}.md"

    content = f"""---
type: email
from: test@example.com
subject: Platinum Tier Test Email
received: {datetime.now().isoformat()}
priority: high
status: pending
---

## Test Email Content

This is a test email for Platinum Tier Cloud/Local handoff verification.

## Expected Flow
1. Cloud Processor should draft a reply
2. Move to Pending_Approval/email/
3. Local Processor should send after approval
4. Move to Done/

## Original Message

Hi,

This is a test message to verify the Platinum Tier Cloud/Local handoff flow.

Best regards,
Test User
"""

    # Create email subdirectory if needed
    email_dir = NEEDS_ACTION_DIR / "email"
    email_dir.mkdir(parents=True, exist_ok=True)

    filepath = email_dir / filename
    filepath.write_text(content, encoding='utf-8')

    return filepath

def create_test_social_task():
    """Create a test social media task in Needs_Action."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"test_social_{timestamp}.md"

    content = f"""---
type: social
platform: linkedin
status: pending
created: {datetime.now().isoformat()}
---

## Social Media Post Request

Create a LinkedIn post about AI automation.

## Post Content

Excited to share that our AI Employee system is now Platinum Tier certified!

The new Cloud/Local work-zone architecture enables:
- 24/7 email monitoring
- Automated social media posting
- Secure approval workflows
- Complete audit trails

#AI #Automation #FutureOfWork

## Expected Flow
1. Cloud Processor should draft the post
2. Move to Pending_Approval/social/
3. Local Processor should post after approval
4. Move to Done/
"""

    # Create social subdirectory if needed
    social_dir = NEEDS_ACTION_DIR / "social"
    social_dir.mkdir(parents=True, exist_ok=True)

    filepath = social_dir / filename
    filepath.write_text(content, encoding='utf-8')

    return filepath

def run_cloud_processor():
    """Run the cloud processor script."""
    print_info("Running Cloud Processor...")

    cloud_script = PROJECT_ROOT / "scripts" / "cloud_processor.py"

    import subprocess
    result = subprocess.run(
        [sys.executable, str(cloud_script), "--scan"],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT)
    )

    return result

def run_local_processor():
    """Run the local processor script."""
    print_info("Running Local Processor...")

    local_script = PROJECT_ROOT / "scripts" / "local_processor.py"

    import subprocess
    result = subprocess.run(
        [sys.executable, str(local_script), "--scan"],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT)
    )

    return result

def approve_pending_tasks():
    """Move pending tasks to Approved directory."""
    print_info("Approving pending tasks...")

    approved_count = 0

    # Check both email and social pending folders
    for category in ["email", "social"]:
        pending_dir = PENDING_APPROVAL_DIR / category
        if not pending_dir.exists():
            continue

        # Move approval files to Approved
        for approval_file in pending_dir.glob("approval_*.md"):
            target = APPROVED_DIR / approval_file.name
            approval_file.rename(target)
            approved_count += 1
            print_success(f"Approved: {approval_file.name}")

        # Also move original task files to Approved
        for task_file in pending_dir.glob("test_*.md"):
            target = APPROVED_DIR / task_file.name
            task_file.rename(target)
            print_success(f"Moved task: {task_file.name}")

    return approved_count

def verify_file_locations():
    """Verify files are in expected locations."""
    locations = {
        "Needs_Action": list(NEEDS_ACTION_DIR.glob("**/*.md")),
        "Pending_Approval": list(PENDING_APPROVAL_DIR.glob("**/*.md")),
        "Approved": list(APPROVED_DIR.glob("*.md")) if APPROVED_DIR.exists() else [],
        "Done": list(DONE_DIR.glob("*.md")) if DONE_DIR.exists() else [],
    }

    print_info("\nFile Locations:")
    for name, files in locations.items():
        print_info(f"  {name}: {len(files)} files")
        for f in files[:3]:  # Show first 3
            print_info(f"    - {f.name}")

    return locations

def run_email_test():
    """Test the complete email flow."""
    print_header("EMAIL HANDOFF TEST")

    # Step 1: Create test task
    print_step(1, "Creating test email task")
    task_file = create_test_email_task()
    print_success(f"Created: {task_file.name}")

    # Step 2: Run cloud processor
    print_step(2, "Running Cloud Processor")
    cloud_result = run_cloud_processor()
    print(cloud_result.stdout)

    # Check if task moved to Pending_Approval
    pending_email = PENDING_APPROVAL_DIR / "email"
    if pending_email.exists():
        pending_files = list(pending_email.glob("*.md"))
        if pending_files:
            print_success(f"Task moved to Pending_Approval/email/")
        else:
            print_error("Task not moved to Pending_Approval")
            return False
    else:
        print_error("Pending_Approval/email directory not created")
        return False

    # Step 3: Approve task
    print_step(3, "Approving task")
    approve_pending_tasks()

    # Step 4: Run local processor
    print_step(4, "Running Local Processor")
    local_result = run_local_processor()
    print(local_result.stdout)

    # Step 5: Verify completion
    print_step(5, "Verifying completion")
    verify_file_locations()

    # Check if task is in Done
    done_files = list(DONE_DIR.glob("test_email_*.md")) if DONE_DIR.exists() else []
    if done_files:
        print_success(f"Task completed in Done/")
        print_header("EMAIL TEST PASSED")
        return True
    else:
        print_error("Task not in Done/")
        print_header("EMAIL TEST FAILED")
        return False

def run_social_test():
    """Test the complete social media flow."""
    print_header("SOCIAL MEDIA HANDOFF TEST")

    # Step 1: Create test task
    print_step(1, "Creating test social task")
    task_file = create_test_social_task()
    print_success(f"Created: {task_file.name}")

    # Step 2: Run cloud processor
    print_step(2, "Running Cloud Processor")
    cloud_result = run_cloud_processor()
    print(cloud_result.stdout)

    # Check if task moved to Pending_Approval
    pending_social = PENDING_APPROVAL_DIR / "social"
    if pending_social.exists():
        pending_files = list(pending_social.glob("*.md"))
        if pending_files:
            print_success(f"Task moved to Pending_Approval/social/")
        else:
            print_error("Task not moved to Pending_Approval")
            return False
    else:
        print_error("Pending_Approval/social directory not created")
        return False

    # Step 3: Approve task
    print_step(3, "Approving task")
    approve_pending_tasks()

    # Step 4: Run local processor
    print_step(4, "Running Local Processor")
    local_result = run_local_processor()
    print(local_result.stdout)

    # Step 5: Verify completion
    print_step(5, "Verifying completion")
    verify_file_locations()

    # Check if task is in Done
    done_files = list(DONE_DIR.glob("test_social_*.md")) if DONE_DIR.exists() else []
    if done_files:
        print_success(f"Task completed in Done/")
        print_header("SOCIAL TEST PASSED")
        return True
    else:
        print_error("Task not in Done/")
        print_header("SOCIAL TEST FAILED")
        return False

def run_full_test():
    """Run both email and social tests."""
    email_passed = run_email_test()
    print("\n")

    social_passed = run_social_test()

    print_header("FULL TEST RESULTS")
    print(f"Email Test:   {Colors.OKGREEN}PASSED{Colors.ENDC} if email_passed else {Colors.FAIL}FAILED{Colors.ENDC}")
    print(f"Social Test:  {Colors.OKGREEN}PASSED{Colors.ENDC} if social_passed else {Colors.FAIL}FAILED{Colors.ENDC}")

    return email_passed and social_passed

def main():
    parser = argparse.ArgumentParser(
        description="Test Cloud/Local Handoff Flow - Platinum Tier"
    )
    parser.add_argument("--email", action="store_true", help="Test email flow only")
    parser.add_argument("--social", action="store_true", help="Test social media flow only")
    parser.add_argument("--full", action="store_true", help="Run full test (both)")
    parser.add_argument("--status", action="store_true", help="Show current status")

    args = parser.parse_args()

    if args.status:
        print_header("CURRENT STATUS")
        verify_file_locations()
        return 0

    if args.email:
        success = run_email_test()
        return 0 if success else 1

    if args.social:
        success = run_social_test()
        return 0 if success else 1

    if args.full:
        success = run_full_test()
        return 0 if success else 1

    parser.print_help()
    return 0

if __name__ == "__main__":
    sys.exit(main())
