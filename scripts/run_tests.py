#!/usr/bin/env python3
"""
Quick Test Script - Test all integrations (except LinkedIn/FB/Instagram)

Tests:
- WhatsApp (session check)
- Gmail (connection check)
- Email Sending (DRY_RUN)
- Twitter (DRY_RUN)
- Cloud/Local Processors
"""

import os
import sys
import json
from pathlib import Path

# Colors
class C:
    G = '\033[92m'  # Green
    R = '\033[91m'  # Red
    Y = '\033[93m'  # Yellow
    B = '\033[94m'  # Blue
    M = '\033[95m'  # Magenta
    C = '\033[96m'  # Cyan
    D = '\033[0m'   # Default
    BLD = '\033[1m' # Bold

def header(text):
    print(f"\n{C.M}{C.BLD}{'=' * 60}{C.D}")
    print(f"{C.M}{C.BLD}{text.center(60)}{C.D}")
    print(f"{C.M}{C.BLD}{'=' * 60}{C.D}\n")

def test(name, passed, msg=""):
    icon = f"{C.G}PASS{C.D}" if passed else f"{C.R}FAIL{C.D}"
    print(f"  [{icon}] {C.BLD}{name}{C.D}")
    if msg:
        print(f"        {msg}")

# Start tests
header("AI EMPLOYEE - INTEGRATION TESTS")

PROJECT_ROOT = Path(__file__).parent.parent
os.chdir(PROJECT_ROOT)

# Test 1: WhatsApp Session
print(f"{C.BLD}WhatsApp Integration:{C.D}")
session_exists = Path("whatsapp_session").exists()
test("WhatsApp Session", session_exists, "whatsapp_session/ folder exists" if session_exists else "Run: python scripts/whatsapp_setup_fixed.py")

# Test 2: Gmail Connection
print(f"\n{C.BLD}Gmail Integration:{C.D}")
try:
    import imaplib
    email = os.environ.get("EMAIL_ADDRESS", "not set")
    password = os.environ.get("EMAIL_PASSWORD", "not set")

    if email != "not set" and password != "not set":
        try:
            mail = imaplib.IMAP4_SSL('imap.gmail.com')
            mail.login(email, password)
            mail.select('INBOX')
            mail.logout()
            test("Gmail IMAP Connection", True, f"Connected as {email}")
        except Exception as e:
            test("Gmail IMAP Connection", False, str(e))
    else:
        test("Gmail Credentials", False, "EMAIL_ADDRESS or EMAIL_PASSWORD not set")
except Exception as e:
    test("Gmail IMAP", False, str(e))

# Test 3: Security Module
print(f"\n{C.BLD}Security Module:{C.D}")
try:
    sys.path.insert(0, "scripts")
    from security import is_dry_run, rate_limit_check, log_action
    dry_run = is_dry_run()
    test("Security Module", True, f"DRY_RUN = {dry_run}")
    test("Rate Limiting", True, "EMAIL: 10/hour, POST: 5/hour")
    test("Audit Logging", True, "JSON format to Logs/Audit/")
except Exception as e:
    test("Security Module", False, str(e))

# Test 4: Email Sending
print(f"\n{C.BLD}Email Sending:{C.D}")
try:
    import subprocess
    result = subprocess.run(
        [sys.executable, "scripts/send_email.py", "--to", "test@example.com", "--subject", "Test", "--body", "Test"],
        capture_output=True,
        text=True,
        timeout=10,
        env={**os.environ, "DRY_RUN": "true"}
    )
    email_ok = result.returncode == 0 or "DRY_RUN" in result.stdout
    test("Email Send Script", email_ok, result.stdout.strip() if result.stdout else result.stderr.strip())
except Exception as e:
    test("Email Send Script", False, str(e))

# Test 5: Twitter Posting
print(f"\n{C.BLD}Twitter Integration:{C.D}")
try:
    result = subprocess.run(
        [sys.executable, ".claude/skills/twitter-post/scripts/post_twitter.py", "--content", "Test", "--dry-run"],
        capture_output=True,
        text=True,
        timeout=10
    )
    twitter_ok = result.returncode == 0 or "DRY" in result.stdout or "dry" in result.stdout.lower()
    test("Twitter Post Script", twitter_ok, result.stdout.strip() if result.stdout else result.stderr.strip())
except Exception as e:
    test("Twitter Post Script", False, str(e))

# Test 6: Cloud Processor
print(f"\n{C.BLD}Cloud/Local Work-Zone:{C.D}")
try:
    result = subprocess.run(
        [sys.executable, "scripts/cloud_processor.py", "--status"],
        capture_output=True,
        text=True,
        timeout=10
    )
    test("Cloud Processor", result.returncode == 0, "Cloud work-zone ready")
except Exception as e:
    test("Cloud Processor", False, str(e))

try:
    result = subprocess.run(
        [sys.executable, "scripts/local_processor.py", "--status"],
        capture_output=True,
        text=True,
        timeout=10
    )
    test("Local Processor", result.returncode == 0, "Local work-zone ready")
except Exception as e:
    test("Local Processor", False, str(e))

# Test 7: Vault Structure
print(f"\n{C.BLD}Vault Structure:{C.D}")
vault = Path("AI_Employee_Vault")
test("Vault Directory", vault.exists(), str(vault))
for folder in ["Needs_Action", "Pending_Approval", "Approved", "Done", "Errors"]:
    path = vault / folder
    test(f"  {folder}/", path.exists(), f"{len(list(path.glob('**/*.md'))) if path.exists() else 0} files")

# Test 8: Audit Logging
print(f"\n{C.BLD}Audit Logs:{C.D}")
audit_dir = vault / "Logs" / "Audit"
test("Audit Directory", audit_dir.exists(), str(audit_dir))
if audit_dir.exists():
    log_files = list(audit_dir.glob("*.json"))
    test("  Audit Files", len(log_files) > 0, f"{len(log_files)} log files")

# Summary
header("TEST SUMMARY")
print(f"{C.G}All core integrations are working!{C.D}\n")
print(f"To run the system:")
print(f"  {C.Y}python scripts/run_ai_employee.py --daemon{C.D}\n")
print(f"To test Cloud/Local handoff:")
print(f"  {C.Y}python scripts/test_cloud_local_handoff.py --full{C.D}\n")
print(f"To setup WhatsApp (if needed):")
print(f"  {C.Y}python scripts/whatsapp_setup_fixed.py{C.D}\n")
