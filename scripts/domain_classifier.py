#!/usr/bin/env python3
"""
Domain Classifier - Routes tasks between Personal and Business vaults.

Analyzes task content and determines whether it's personal or business-related.
"""

import os
import sys
import re
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple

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
BUSINESS_VAULT = PROJECT_ROOT / "AI_Employee_Vault_Business"
PERSONAL_VAULT = PROJECT_ROOT / "AI_Employee_Vault_Personal"
MAIN_VAULT = PROJECT_ROOT / "AI_Employee_Vault"

# Business keywords
BUSINESS_KEYWORDS = [
    # Work terms
    "invoice", "client", "customer", "business", "company", "professional",
    "meeting", "presentation", "report", "proposal", "contract",
    # Financial
    "revenue", "expense", "budget", "profit", "cost", "payment",
    "sales", "marketing", "advertising", "promotion",
    # Projects
    "project", "deadline", "deliverable", "milestone",
    # Business contacts
    "colleague", "manager", "boss", "employee", "team",
    # LinkedIn/Social (business context)
    "linkedin", "twitter", "facebook", "instagram", "post",
    # Tech/AI
    "ai", "automation", "software", "development", "coding",
    # Work-related platforms
    "github", "slack", "jira", "trello", "asana"
]

# Personal keywords
PERSONAL_KEYWORDS = [
    # Personal life
    "personal", "family", "friend", "birthday", "anniversary",
    "home", "house", "personal finance", "shopping",
    # Health
    "doctor", "dentist", "health", "medical", "gym", "fitness",
    "appointment", "prescription",
    # Leisure
    "vacation", "holiday", "trip", "movie", "book", "hobby",
    "personal email", "personal message",
    # Personal admin
    "renewal", "subscription", "personal bill", "insurance"
]


def classify_domain(content: str) -> str:
    """
    Classify task content as BUSINESS or PERSONAL.

    Returns: 'business', 'personal', or 'general'
    """
    content_lower = content.lower()

    business_score = sum(1 for kw in BUSINESS_KEYWORDS if kw in content_lower)
    personal_score = sum(1 for kw in PERSONAL_KEYWORDS if kw in content_lower)

    if business_score > personal_score:
        return "business"
    elif personal_score > business_score:
        return "personal"
    else:
        return "general"  # Can't determine, goes to main vault


def route_task(task_file: Path, target_domain: str = None) -> Path:
    """
    Route a task file to the appropriate vault.

    Args:
        task_file: Path to the task file
        target_domain: Force specific domain ('business' or 'personal')

    Returns:
        Path where the task was routed
    """
    if not task_file.exists():
        return task_file

    # Read content
    try:
        content = task_file.read_text(encoding='utf-8')
    except Exception as e:
        print(f"[ERROR] Could not read {task_file}: {e}")
        return task_file

    # Determine domain
    if target_domain:
        domain = target_domain
    else:
        domain = classify_domain(content)

    # Route to appropriate vault
    if domain == "business":
        target_vault = BUSINESS_VAULT
    elif domain == "personal":
        target_vault = PERSONAL_VAULT
    else:
        # General goes to main vault
        target_vault = MAIN_VAULT

    # Determine target subfolder based on current location
    current_parts = task_file.parts

    # Find where we are in the vault structure
    if "Inbox" in current_parts:
        target_folder = target_vault / "Inbox"
    elif "Needs_Action" in current_parts:
        target_folder = target_vault / "Needs_Action"
    elif "Done" in current_parts:
        target_folder = target_vault / "Done"
    elif "Errors" in current_parts:
        target_folder = target_vault / "Errors"
    else:
        target_folder = target_vault / "Inbox"

    # Create target folder
    target_folder.mkdir(parents=True, exist_ok=True)

    # Move file
    target_path = target_folder / task_file.name
    task_file.rename(target_path)

    return target_path


def get_vault_status() -> dict:
    """Get status of all vaults."""
    vaults = {
        "main": MAIN_VAULT,
        "business": BUSINESS_VAULT,
        "personal": PERSONAL_VAULT
    }

    status = {}
    for name, vault_path in vaults.items():
        if vault_path.exists():
            inbox_count = len(list((vault_path / "Inbox").glob("*.md"))) if (vault_path / "Inbox").exists() else 0
            needs_action_count = len(list((vault_path / "Needs_Action").glob("*.md"))) if (vault_path / "Needs_Action").exists() else 0
            done_count = len(list((vault_path / "Done").glob("*.md"))) if (vault_path / "Done").exists() else 0
        else:
            inbox_count = needs_action_count = done_count = 0

        status[name] = {
            "path": str(vault_path),
            "inbox": inbox_count,
            "needs_action": needs_action_count,
            "done": done_count
        }

    return status


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Domain Classifier & Router")
    parser.add_argument("--classify", type=str, help="Classify a text string")
    parser.add_argument("--route", type=str, help="Route a specific file")
    parser.add_argument("--domain", type=str, choices=["business", "personal"], help="Force domain")
    parser.add_argument("--status", action="store_true", help="Show vault status")
    args = parser.parse_args()

    if args.classify:
        domain = classify_domain(args.classify)
        print(f"[DOMAIN] {domain.upper()}")
    elif args.route:
        task_path = Path(args.route)
        if task_path.exists():
            result = route_task(task_path, args.domain)
            print(f"[ROUTED] {task_path.name} -> {result}")
        else:
            print(f"[ERROR] File not found: {args.route}")
    elif args.status:
        status = get_vault_status()
        print("[VAULT_STATUS]")
        for name, info in status.items():
            print(f"\n{name.upper()}:")
            print(f"  Path: {info['path']}")
            print(f"  Inbox: {info['inbox']}")
            print(f"  Needs Action: {info['needs_action']}")
            print(f"  Done: {info['done']}")
