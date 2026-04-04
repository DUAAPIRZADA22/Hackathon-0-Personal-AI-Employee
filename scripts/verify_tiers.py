#!/usr/bin/env python3
"""
Complete Tier Verification Script
Checks all requirements for Bronze, Silver, Gold, and Platinum tiers
"""

from pathlib import Path
import sys

def check(path):
    return Path(path).exists()

def count_files(path):
    p = Path(path)
    return len(list(p.glob('**/*'))) if p.is_dir() else 0

print("=" * 60)
print("AI EMPLOYEE - COMPLETE TIER VERIFICATION")
print("=" * 60)

vault = Path("AI_Employee_Vault")
scripts = Path("scripts")
skills = Path(".claude/skills")
mcp_servers = Path("mcp-servers")

# ============================================================================
# BRONZE TIER
# ============================================================================
print("\n" + "=" * 60)
print("BRONZE TIER - Foundation")
print("=" * 60)

bronze_checks = {
    "Dashboard.md": vault / "Dashboard.md",
    "Company_Handbook.md": vault / "Company_Handbook.md",
    "Inbox folder": vault / "Inbox",
    "Needs_Action folder": vault / "Needs_Action",
    "Done folder": vault / "Done",
}

bronze_pass = 0
bronze_total = len(bronze_checks)

for name, path in bronze_checks.items():
    exists = check(path)
    if exists:
        bronze_pass += 1
    count = count_files(path) if exists and path.is_dir() else 0
    status = "PASS" if exists else "FAIL"
    print(f"  [{status}] {name}: {count} files" if count > 0 else f"  [{status}] {name}")

# Watchers
print("\nWatcher Scripts (at least 1):")
watchers = [
    "scripts/watch_gmail.py",
    "scripts/filesystem_watcher.py",
    "scripts/whatsapp_watcher.py",
    "scripts/watch_inbox.py",
]
watcher_count = sum(1 for w in watchers if check(w))
bronze_total += 1
if watcher_count >= 1:
    bronze_pass += 1
    print(f"  [PASS] {watcher_count}+ watchers found")
else:
    print(f"  [FAIL] No watchers found")

# Agent Skills
print(f"\nAgent Skills: {len(list(skills.glob('*')))} found")
bronze_total += 1
if len(list(skills.glob('*'))) > 0:
    bronze_pass += 1

# ============================================================================
# SILVER TIER
# ============================================================================
print("\n" + "=" * 60)
print("SILVER TIER - Functional Assistant")
print("=" * 60)

# Multiple Watchers (2+)
print("\nMultiple Watchers (2+ required):")
silver_watchers = [
    ("Gmail Watcher", "scripts/watch_gmail.py"),
    ("WhatsApp Watcher", "scripts/whatsapp_watcher.py"),
    ("LinkedIn Automation", "scripts/linkedin_automation.py"),
    ("File System Watcher", "scripts/filesystem_watcher.py"),
]
silver_watcher_count = sum(1 for _, w in silver_watchers if check(w))
silver_pass = 1 if silver_watcher_count >= 2 else 0
silver_total = 1
for name, path in silver_watchers:
    exists = check(path)
    print(f"  [{'PASS' if exists else 'SKIP'}] {name}")
print(f"  Summary: {silver_watcher_count}/4 watchers ({'PASS' if silver_watcher_count >= 2 else 'FAIL'})")

# LinkedIn Auto-Post
print("\nLinkedIn Auto-Post:")
linkedin_files = [
    "scripts/generate_linkedin_content.py",
    "scripts/generate_linkedin_post.py",
    "scripts/post_linkedin.py",
    ".claude/skills/linkedin-post",
]
silver_total += 1
linkedin_count = sum(1 for f in linkedin_files if check(f))
if linkedin_count >= 2:
    silver_pass += 1
    print(f"  [PASS] LinkedIn posting ({linkedin_count}/4 files)")
else:
    print(f"  [FAIL] LinkedIn posting ({linkedin_count}/4 files)")

# Claude Reasoning Loop (Plan.md)
print("\nClaude Reasoning Loop (Plan.md):")
silver_total += 1
plans = list((vault / "Needs_Action").glob("Plan_*.md")) if (vault / "Needs_Action").exists() else []
if plans:
    silver_pass += 1
    print(f"  [PASS] {len(plans)} Plan.md files created")
else:
    print(f"  [FAIL] No Plan.md files found")

# MCP Server
print("\nMCP Server:")
silver_total += 1
if mcp_servers.exists() and len(list(mcp_servers.glob("*"))) > 0:
    silver_pass += 1
    print(f"  [PASS] MCP servers: {len(list(mcp_servers.glob('*')))} found")
    for s in mcp_servers.glob("*"):
        print(f"    - {s.name}")
else:
    print(f"  [FAIL] No MCP servers")

# Human-in-the-Loop Approval
print("\nHuman-in-the-Loop Approval:")
approval_files = [
    ("Pending_Approval", vault / "Pending_Approval"),
    ("Approved", vault / "Approved"),
    ("request_approval.py", "scripts/request_approval.py"),
]
silver_total += 1
approval_count = sum(1 for _, f in approval_files if check(f))
if approval_count >= 2:
    silver_pass += 1
    print(f"  [PASS] Approval workflow ({approval_count}/3)")
else:
    print(f"  [FAIL] Approval workflow ({approval_count}/3)")

# Scheduling
print("\nScheduling:")
silver_total += 1
scheduler_files = ["scripts/scheduler_integration.py", "scripts/install_cron.py"]
scheduler_count = sum(1 for f in scheduler_files if check(f))
if scheduler_count >= 1:
    silver_pass += 1
    print(f"  [PASS] Scheduling ({scheduler_count}/2)")
else:
    print(f"  [FAIL] Scheduling ({scheduler_count}/2)")

# ============================================================================
# GOLD TIER
# ============================================================================
print("\n" + "=" * 60)
print("GOLD TIER - Autonomous Employee")
print("=" * 60)

# Cross-Domain Integration
print("\nCross-Domain Integration (Personal + Business):")
gold_domain_files = [
    ("Business_Goals.md", vault / "Business_Goals.md"),
    ("Personal/profile.json", vault / "Personal/profile.json"),
    ("Personal/behavior.md", vault / "Personal/behavior.md"),
]
gold_pass = 0
gold_total = 1
domain_count = sum(1 for _, f in gold_domain_files if check(f))
if domain_count >= 2:
    gold_pass += 1
    print(f"  [PASS] Cross-domain ({domain_count}/3)")
else:
    print(f"  [FAIL] Cross-domain ({domain_count}/3)")

# Odoo/Accounting
print("\nOdoo Accounting Integration:")
gold_total += 1
odoo_files = [
    ("accounting_manager.py", "scripts/accounting_manager.py"),
    ("account_system.py", "scripts/account_system.py"),
    ("odoo-mcp", "mcp-servers/odoo-mcp"),
    ("odoo-docker", "odoo-docker"),
]
odoo_count = sum(1 for _, f in odoo_files if check(f))
if odoo_count >= 2:
    gold_pass += 1
    print(f"  [PASS] Accounting system ({odoo_count}/4)")
else:
    print(f"  [FAIL] Accounting system ({odoo_count}/4)")

# Facebook & Instagram
print("\nFacebook & Instagram Integration:")
gold_total += 1
social_files = [
    ("instagram_post.py", "scripts/instagram_post.py"),
    ("test_instagram.py", "scripts/test_instagram.py"),
    ("social-meta skill", ".claude/skills/social-meta"),
]
social_count = sum(1 for _, f in social_files if check(f))
if social_count >= 2:
    gold_pass += 1
    print(f"  [PASS] FB/Instagram ({social_count}/3)")
else:
    print(f"  [FAIL] FB/Instagram ({social_count}/3)")

# Twitter/X
print("\nTwitter/X Integration:")
gold_total += 1
twitter_files = [
    ("twitter_automation.py", "scripts/twitter_automation.py"),
    ("test_twitter.py", "scripts/test_twitter.py"),
    ("twitter-post skill", ".claude/skills/twitter-post"),
]
twitter_count = sum(1 for _, f in twitter_files if check(f))
if twitter_count >= 1:
    gold_pass += 1
    print(f"  [PASS] Twitter/X ({twitter_count}/3)")
else:
    print(f"  [FAIL] Twitter/X ({twitter_count}/3)")

# Multiple MCP Servers
print("\nMultiple MCP Servers:")
gold_total += 1
if mcp_servers.exists():
    mcp_count = len(list(mcp_servers.glob("*")))
    if mcp_count >= 2:
        gold_pass += 1
        print(f"  [PASS] {mcp_count} MCP servers")
    else:
        print(f"  [FAIL] Only {mcp_count} MCP server(s)")
else:
    print(f"  [FAIL] No MCP servers folder")

# CEO Briefing
print("\nWeekly Business & Accounting Audit (CEO Briefing):")
gold_total += 1
briefing_files = [
    ("ceo_briefing.py", "scripts/ceo_briefing.py"),
    ("weekly_ceo_briefing.py", "scripts/weekly_ceo_briefing.py"),
    ("Briefings folder", vault / "Briefings"),
]
briefing_count = sum(1 for _, f in briefing_files if check(f))
if briefing_count >= 2:
    gold_pass += 1
    print(f"  [PASS] CEO Briefing ({briefing_count}/3)")
else:
    print(f"  [FAIL] CEO Briefing ({briefing_count}/3)")

# Error Recovery
print("\nError Recovery:")
gold_total += 1
error_files = [
    ("error_recovery.py", "scripts/error_recovery.py"),
    ("retry_logic.py", "scripts/retry_logic.py"),
]
error_count = sum(1 for _, f in error_files if check(f))
if error_count >= 1:
    gold_pass += 1
    print(f"  [PASS] Error recovery ({error_count}/2)")
else:
    print(f"  [FAIL] Error recovery ({error_count}/2)")

# Audit Logging
print("\nComprehensive Audit Logging:")
gold_total += 1
audit_files = [
    ("audit_logger.py", "scripts/audit_logger.py"),
    ("security.py", "scripts/security.py"),
    ("Audit logs folder", vault / "Logs/Audit"),
]
audit_count = sum(1 for _, f in audit_files if check(f))
if audit_count >= 2:
    gold_pass += 1
    print(f"  [PASS] Audit logging ({audit_count}/3)")
else:
    print(f"  [FAIL] Audit logging ({audit_count}/3)")

# Ralph Wiggum Loop
print("\nRalph Wiggum Loop:")
gold_total += 1
ralph_files = [
    ("ralph_wiggum_loop.py", "scripts/ralph_wiggum_loop.py"),
    ("ralph-chain skill", ".claude/skills/ralph-chain"),
]
ralph_count = sum(1 for _, f in ralph_files if check(f))
if ralph_count >= 1:
    gold_pass += 1
    print(f"  [PASS] Ralph Wiggum ({ralph_count}/2)")
else:
    print(f"  [FAIL] Ralph Wiggum ({ralph_count}/2)")

# Documentation
print("\nArchitecture Documentation:")
gold_total += 1
doc_files = [
    ("ARCHITECTURE.md", "ARCHITECTURE.md"),
    ("GOLD_TIER_COMPLETE.md", "GOLD_TIER_COMPLETE.md"),
]
doc_count = sum(1 for _, f in doc_files if check(f))
if doc_count >= 1:
    gold_pass += 1
    print(f"  [PASS] Documentation ({doc_count}/2)")
else:
    print(f"  [FAIL] Documentation ({doc_count}/2)")

# ============================================================================
# PLATINUM TIER
# ============================================================================
print("\n" + "=" * 60)
print("PLATINUM TIER - Always-On Cloud + Local")
print("=" * 60)

# Cloud/Local Work-Zone
print("\nCloud/Local Work-Zone:")
platinum_files = [
    ("cloud_processor.py", "scripts/cloud_processor.py"),
    ("local_processor.py", "scripts/local_processor.py"),
]
platinum_pass = 0
platinum_total = 1
processor_count = sum(1 for _, f in platinum_files if check(f))
if processor_count >= 2:
    platinum_pass += 1
    print(f"  [PASS] Work-zone processors ({processor_count}/2)")
else:
    print(f"  [FAIL] Work-zone processors ({processor_count}/2)")

# Vault Sync Folders
print("\nVault Sync Folders:")
platinum_total += 1
sync_folders = [
    ("Needs_Action", vault / "Needs_Action"),
    ("In_Progress", vault / "In_Progress"),
    ("Pending_Approval", vault / "Pending_Approval"),
    ("Approved", vault / "Approved"),
]
sync_count = sum(1 for _, f in sync_folders if check(f))
if sync_count >= 3:
    platinum_pass += 1
    print(f"  [PASS] Sync folders ({sync_count}/4)")
else:
    print(f"  [FAIL] Sync folders ({sync_count}/4)")

# Security Features (DRY_RUN, Rate Limiting)
print("\nSecurity Features (DRY_RUN, Rate Limiting):")
platinum_total += 1
security_py = Path("scripts/security.py")
if check("scripts/security.py"):
    content = security_py.read_text()
    has_dry_run = "is_dry_run" in content
    has_rate_limit = "rate_limit" in content.lower()
    has_audit = "log_action" in content

    if has_dry_run and has_rate_limit and has_audit:
        platinum_pass += 1
        print(f"  [PASS] Security module")
        print(f"    - DRY_RUN mode: YES")
        print(f"    - Rate limiting: YES")
        print(f"    - Audit logging: YES")
    else:
        print(f"  [FAIL] Security module incomplete")
else:
    print(f"  [FAIL] Security module not found")

# Odoo Cloud Deployment
print("\nOdoo Cloud Deployment:")
platinum_total += 1
odoo_cloud_files = [
    ("odoo-docker folder", "odoo-docker"),
    ("docker-compose.yml", "odoo-docker/docker-compose.yml"),
]
odoo_cloud_count = sum(1 for _, f in odoo_cloud_files if check(f))
if odoo_cloud_count >= 1:
    platinum_pass += 1
    print(f"  [PASS] Odoo deployment ({odoo_cloud_count}/2)")
else:
    print(f"  [FAIL] Odoo deployment ({odoo_cloud_count}/2)")

# 24/7 Operation
print("\n24/7 Operation Support:")
platinum_total += 1
ops_files = [
    ("run_ai_employee.py", "scripts/run_ai_employee.py"),
    ("base_watcher.py", "scripts/base_watcher.py"),
]
ops_count = sum(1 for _, f in ops_files if check(f))
if ops_count >= 1:
    platinum_pass += 1
    print(f"  [PASS] Orchestrator ({ops_count}/2)")
else:
    print(f"  [FAIL] Orchestrator ({ops_count}/2)")

# Platinum Demo
print("\nPlatinum Demo:")
platinum_total += 1
demo_files = [
    ("test_cloud_local_handoff.py", "scripts/test_cloud_local_handoff.py"),
    ("platinum_demo.py", "scripts/platinum_demo.py"),
    ("PLATINUM_TIER_COMPLETE.md", "PLATINUM_TIER_COMPLETE.md"),
]
demo_count = sum(1 for _, f in demo_files if check(f))
if demo_count >= 2:
    platinum_pass += 1
    print(f"  [PASS] Demo files ({demo_count}/3)")
else:
    print(f"  [FAIL] Demo files ({demo_count}/3)")

# Dashboard
print("\nWeb Dashboard:")
platinum_total += 1
if check("dashboard/app.py"):
    platinum_pass += 1
    print(f"  [PASS] Web dashboard (dashboard/app.py)")
else:
    print(f"  [FAIL] Web dashboard")

# WhatsApp Session (Local only)
print("\nWhatsApp (Local Only - No Cloud):")
platinum_total += 1
whatsapp_session = Path("whatsapp_session")
if whatsapp_session.exists():
    platinum_pass += 1
    print(f"  [PASS] WhatsApp session (Local only)")
else:
    print(f"  [SKIP] WhatsApp session not set up")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 60)
print("TIER COMPLETION SUMMARY")
print("=" * 60)

bronze_pct = int((bronze_pass / bronze_total) * 100) if bronze_total > 0 else 0
silver_pct = int((silver_pass / silver_total) * 100) if silver_total > 0 else 0
gold_pct = int((gold_pass / gold_total) * 100) if gold_total > 0 else 0
platinum_pct = int((platinum_pass / platinum_total) * 100) if platinum_total > 0 else 0

print(f"\nBRONZE TIER:  {bronze_pass}/{bronze_total} ({bronze_pct}%)")
print(f"  Status: {'COMPLETE' if bronze_pct >= 80 else 'INCOMPLETE'}")

print(f"\nSILVER TIER:  {silver_pass}/{silver_total} ({silver_pct}%)")
print(f"  Status: {'COMPLETE' if silver_pct >= 80 else 'INCOMPLETE'}")

print(f"\nGOLD TIER:    {gold_pass}/{gold_total} ({gold_pct}%)")
print(f"  Status: {'COMPLETE' if gold_pct >= 80 else 'INCOMPLETE'}")

print(f"\nPLATINUM TIER: {platinum_pass}/{platinum_total} ({platinum_pct}%)")
print(f"  Status: {'COMPLETE' if platinum_pct >= 80 else 'INCOMPLETE'}")

print("\n" + "=" * 60)

# Overall status
all_complete = (
    bronze_pct >= 80 and
    silver_pct >= 80 and
    gold_pct >= 80 and
    platinum_pct >= 80
)

if all_complete:
    print("\n*** ALL TIERS COMPLETE! ***\n")
else:
    print("\n*** SOME TIRES INCOMPLETE - SEE DETAILS ABOVE ***\n")

print("=" * 60)

sys.exit(0 if all_complete else 1)
