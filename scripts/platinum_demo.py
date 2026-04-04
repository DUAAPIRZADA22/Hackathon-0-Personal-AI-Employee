#!/usr/bin/env python3
"""
Platinum Tier End-to-End Demo

This script demonstrates the complete AI Employee Platinum Tier system
including all features:
- Bronze: File watching, task processing
- Silver: Gmail, LinkedIn, scheduling
- Gold: Ralph chaining, CEO briefing, audit logs
- Platinum: Cloud/Local work zones, 24/7 operation, WhatsApp, retry logic

USAGE:
    python platinum_demo.py --demo full
    python platinum_demo.py --demo bronze
    python platinum_demo.py --demo whatsapp
    python platinum_demo.py --status
"""

import os
import sys
import json
import time
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
VAULT_ROOT = PROJECT_ROOT / "AI_Employee_Vault"
LOGS_DIR = PROJECT_ROOT / "logs"
AUDIT_DIR = VAULT_ROOT / "Logs" / "Audit"

# Colors
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_banner():
    """Print the demo banner."""
    banner = f"""
{Colors.OKCYAN}{Colors.BOLD}
============================================================
              AI EMPLOYEE - PLATINUM TIER DEMO
              Complete Automation System Showcase
============================================================
{Colors.ENDC}"""
    print(banner)

def print_section(title):
    """Print a section header."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{title.center(60)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}\n")

def print_feature(feature, status, description):
    """Print a feature with status."""
    status_icon = f"{Colors.OKGREEN}[OK]{Colors.ENDC}" if status else f"{Colors.FAIL}[FAIL]{Colors.ENDC}"
    print(f"  {status_icon} {Colors.BOLD}{feature}{Colors.ENDC}")
    print(f"    {Colors.OKCYAN}{description}{Colors.ENDC}\n")

def print_tier(tier_name, features: List[Dict[str, Any]]):
    """Print a tier's features."""
    print(f"{Colors.OKBLUE}{Colors.BOLD}TIER: {tier_name}{Colors.ENDC}\n")
    for feature in features:
        print_feature(
            feature["name"],
            feature.get("status", True),
            feature["description"]
        )

def check_system_status() -> Dict[str, Any]:
    """Check the current system status."""
    status = {
        "timestamp": datetime.now().isoformat(),
        "vault_exists": VAULT_ROOT.exists(),
        "logs_exist": LOGS_DIR.exists(),
        "audit_exists": AUDIT_DIR.exists(),
        "services": {},
        "files": {},
        "audit_count": 0
    }

    # Check directory counts
    for dir_name in ["Needs_Action", "In_Progress", "Done", "Errors"]:
        dir_path = VAULT_ROOT / dir_name
        if dir_path.exists():
            status["files"][dir_name] = len(list(dir_path.glob("**/*.md")))
        else:
            status["files"][dir_name] = 0

    # Check audit logs
    if AUDIT_DIR.exists():
        audit_files = list(AUDIT_DIR.glob("*.json"))
        status["audit_count"] = len(audit_files)

        # Count today's actions
        today_file = AUDIT_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.json"
        if today_file.exists():
            lines = today_file.read_text().strip().split('\n')
            status["today_actions"] = len([l for l in lines if l.strip()])
        else:
            status["today_actions"] = 0

    # Check security settings
    status["dry_run"] = os.environ.get("DRY_RUN", "false").lower() == "true"

    return status

def show_system_status():
    """Display the current system status."""
    print_section("SYSTEM STATUS")

    status = check_system_status()

    print(f"{Colors.BOLD}System Information:{Colors.ENDC}")
    print(f"  Timestamp: {status['timestamp']}")
    print(f"  Vault Root: {VAULT_ROOT}")
    print(f"  Dry Run Mode: {Colors.WARNING if status['dry_run'] else Colors.OKGREEN}{status['dry_run']}{Colors.ENDC}\n")

    print(f"{Colors.BOLD}File Counts:{Colors.ENDC}")
    for dir_name, count in status["files"].items():
        print(f"  {dir_name}: {count} files")

    print(f"\n{Colors.BOLD}Audit Log:{Colors.ENDC}")
    print(f"  Total audit files: {status['audit_count']}")
    print(f"  Actions today: {status.get('today_actions', 0)}")

def show_tier_features():
    """Display all tier features."""
    print_section("AI EMPLOYEE TIERS & FEATURES")

    # Bronze Tier
    print_tier("BRONZE", [
        {"name": "File System Watcher", "description": "Monitors folders for new files", "status": True},
        {"name": "Task Processing", "description": "Processes tasks from Needs_Action/", "status": True},
        {"name": "Basic Logging", "description": "Logs all actions and errors", "status": True},
    ])

    # Silver Tier
    print_tier("SILVER", [
        {"name": "Gmail Integration", "description": "Watches Gmail for new emails", "status": True},
        {"name": "LinkedIn Posting", "description": "Automated LinkedIn content posting", "status": True},
        {"name": "Task Scheduling", "description": "Schedule tasks for specific times", "status": True},
        {"name": "Email Sending", "description": "Send emails via Gmail SMTP", "status": True},
    ])

    # Gold Tier
    print_tier("GOLD", [
        {"name": "Ralph Chaining", "description": "Auto-chain related tasks together", "status": True},
        {"name": "CEO Briefing", "description": "Generate daily executive summaries", "status": True},
        {"name": "Audit Logging", "description": "Complete audit trail in JSON format", "status": True},
        {"name": "Error Recovery", "description": "Auto-retry failed tasks with backoff", "status": True},
    ])

    # Platinum Tier
    print_tier("PLATINUM", [
        {"name": "Cloud Work-Zone", "description": "Cloud VM for email triage and drafting", "status": True},
        {"name": "Local Work-Zone", "description": "Local execution for sensitive actions", "status": True},
        {"name": "WhatsApp Integration", "description": "Monitor WhatsApp for urgent messages", "status": True},
        {"name": "24/7 Operation", "description": "Continuous monitoring and processing", "status": True},
        {"name": "DRY_RUN Mode", "description": "Test mode for safe deployment", "status": True},
        {"name": "Rate Limiting", "description": "Prevent API abuse with rate limits", "status": True},
        {"name": "Approval Workflow", "description": "Human approval for critical actions", "status": True},
    ])

def demo_bronze_tier():
    """Demonstrate Bronze Tier features."""
    print_section("BRONZE TIER DEMO - File Watching")

    print(f"{Colors.BOLD}Creating a test task in Needs_Action/...{Colors.ENDC}\n")

    # Create a test task
    test_file = VAULT_ROOT / "Needs_Action" / f"demo_bronze_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    test_file.write_text("""---
type: task
priority: medium
status: pending
created: {timestamp}
---

## Demo Task

This is a Bronze Tier demonstration task.

## Actions Required
- [ ] Review the task
- [ ] Process the task
- [ ] Move to Done/
""".format(timestamp=datetime.now().isoformat()))

    print(f"{Colors.OKGREEN}[OK] Created: {test_file.name}{Colors.ENDC}")
    print(f"{Colors.OKCYAN}  The file system watcher would pick this up automatically.{Colors.ENDC}")
    print(f"{Colors.OKCYAN}  In production, tasks are processed every 60 seconds.{Colors.ENDC}\n")

def demo_silver_tier():
    """Demonstrate Silver Tier features."""
    print_section("SILVER TIER DEMO - Gmail & LinkedIn")

    print(f"{Colors.BOLD}Gmail Watcher:{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Monitors Gmail for new emails{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Creates tasks in Needs_Action/email/{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Extracts: subject, sender, body{Colors.ENDC}\n")

    print(f"{Colors.BOLD}LinkedIn Integration:{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Generates and posts LinkedIn content{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Supports text posts and articles{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Includes hashtags and mentions{Colors.ENDC}\n")

    print(f"{Colors.BOLD}Email Sending:{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Sends via Gmail SMTP with TLS{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Rate limited to 10 emails/hour{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Full audit logging{Colors.ENDC}\n")

def demo_gold_tier():
    """Demonstrate Gold Tier features."""
    print_section("GOLD TIER DEMO - Ralph Chaining & CEO Briefing")

    print(f"{Colors.BOLD}Ralph Chaining:{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Automatically chains related tasks{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Example: Email received -> Task created -> Reply drafted -> Sent{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Reduces manual intervention{Colors.ENDC}\n")

    print(f"{Colors.BOLD}CEO Briefing:{Colors.ENDC}")
    briefing_file = VAULT_ROOT / "Briefings"
    if briefing_file.exists():
        briefings = list(briefing_file.glob("*.md"))
        if briefings:
            latest = max(briefings, key=lambda p: p.stat().st_mtime)
            print(f"  {Colors.OKGREEN}[OK] Latest briefing: {latest.name}{Colors.ENDC}")
            print(f"  {Colors.OKCYAN}  Contains: Task summary, decisions, metrics{Colors.ENDC}\n")

    print(f"{Colors.BOLD}Audit Logging:{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- All actions logged in JSON format{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Includes: timestamp, actor, target, result{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Automatic rotation after 90 days{Colors.ENDC}\n")

def demo_platinum_tier():
    """Demonstrate Platinum Tier features."""
    print_section("PLATINUM TIER DEMO - Cloud/Local Architecture")

    print(f"{Colors.BOLD}Cloud Work-Zone (Cloud VM):{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Email triage and categorization{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Draft email replies{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Draft social media posts{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Creates approval requests{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- NO final sending/posting/payment{Colors.ENDC}\n")

    print(f"{Colors.BOLD}Local Work-Zone (Your Machine):{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Final email sending{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Social media posting{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Payment processing{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- WhatsApp session handling{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Approval decisions{Colors.ENDC}\n")

    print(f"{Colors.BOLD}Security Features:{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- DRY_RUN mode for testing{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Rate limiting (email: 10/h, post: 5/h){Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Human approval workflow{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Complete audit trail{Colors.ENDC}\n")

def demo_whatsapp():
    """Demonstrate WhatsApp integration."""
    print_section("WHATSAPP INTEGRATION DEMO")

    print(f"{Colors.BOLD}WhatsApp Watcher Features:{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Monitors WhatsApp Web for urgent messages{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Detects keywords: urgent, asap, invoice, payment, help{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Creates action files in Needs_Action/{Colors.ENDC}")
    print(f"  {Colors.OKCYAN}- Persistent session (stays logged in){Colors.ENDC}\n")

    print(f"{Colors.BOLD}To Setup WhatsApp:{Colors.ENDC}")
    print(f"  {Colors.WARNING}1. Run: python scripts/whatsapp_setup_fixed.py{Colors.ENDC}")
    print(f"  {Colors.WARNING}2. Scan QR code with your phone{Colors.ENDC}")
    print(f"  {Colors.WARNING}3. Run: python scripts/whatsapp_watcher.py --daemon{Colors.ENDC}\n")

    # Check for existing WhatsApp messages
    whatsapp_tasks = list((VAULT_ROOT / "Needs_Action").glob("WHATSAPP_*.md"))
    if whatsapp_tasks:
        print(f"{Colors.OKGREEN}[OK] Found {len(whatsapp_tasks)} WhatsApp messages processed{Colors.ENDC}\n")

def run_full_demo():
    """Run the complete demo."""
    print_banner()

    # Show system status
    show_system_status()

    # Show all features
    show_tier_features()

    # Demo each tier
    demo_bronze_tier()
    time.sleep(1)

    demo_silver_tier()
    time.sleep(1)

    demo_gold_tier()
    time.sleep(1)

    demo_platinum_tier()
    time.sleep(1)

    demo_whatsapp()

    # Final summary
    print_section("DEMO COMPLETE")

    print(f"{Colors.BOLD}Your AI Employee is ready!{Colors.ENDC}\n")
    print(f"{Colors.OKCYAN}To start the full system:{Colors.ENDC}")
    print(f"  {Colors.WARNING}1. Configure credentials in .env file{Colors.ENDC}")
    print(f"  {Colors.WARNING}2. Run: python scripts/run_ai_employee.py --daemon{Colors.ENDC}")
    print(f"  {Colors.WARNING}3. Check status: python scripts/run_ai_employee.py --status{Colors.ENDC}\n")

    print(f"{Colors.OKCYAN}To test Cloud/Local handoff:{Colors.ENDC}")
    print(f"  {Colors.WARNING}python scripts/test_cloud_local_handoff.py --full{Colors.ENDC}\n")

    print(f"{Colors.OKCYAN}Dashboard will be available at:{Colors.ENDC}")
    print(f"  {Colors.OKBLUE}http://localhost:5000{Colors.ENDC}\n")

def main():
    parser = argparse.ArgumentParser(
        description="AI Employee Platinum Tier Demo"
    )
    parser.add_argument("--demo", choices=["full", "bronze", "silver", "gold", "platinum", "whatsapp"],
                       help="Run specific demo")
    parser.add_argument("--status", action="store_true", help="Show system status")

    args = parser.parse_args()

    if args.status:
        show_system_status()
        return 0

    if args.demo == "full":
        run_full_demo()
    elif args.demo == "bronze":
        demo_bronze_tier()
    elif args.demo == "silver":
        demo_silver_tier()
    elif args.demo == "gold":
        demo_gold_tier()
    elif args.demo == "platinum":
        demo_platinum_tier()
    elif args.demo == "whatsapp":
        demo_whatsapp()
    else:
        run_full_demo()

    return 0

if __name__ == "__main__":
    sys.exit(main())
