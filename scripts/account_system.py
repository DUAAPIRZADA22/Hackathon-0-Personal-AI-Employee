#!/usr/bin/env python3
"""
Account System - Manage profiles and context switching between domains.

Provides seamless handoff between Personal and Business AI Employee modes.
"""

import os
import sys
import json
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
ACCOUNTS_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Accounts"
ACCOUNTS_DIR.mkdir(parents=True, exist_ok=True)

CONTEXT_FILE = ACCOUNTS_DIR / "current_context.json"
HISTORY_FILE = ACCOUNTS_DIR / "context_history.json"


class AccountSystem:
    """Manage AI Employee accounts and context switching."""

    def __init__(self):
        self.current_context = self._load_current_context()
        self.history = self._load_history()

    def _load_current_context(self) -> Dict[str, Any]:
        """Load current context."""
        if CONTEXT_FILE.exists():
            try:
                with open(CONTEXT_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass

        # Default context
        return {
            "domain": "business",  # business or personal
            "account": "default",
            "mode": "active",
            "switched_at": datetime.now().isoformat(),
            "session_id": datetime.now().strftime("%Y%m%d_%H%M%S")
        }

    def _save_current_context(self):
        """Save current context."""
        with open(CONTEXT_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.current_context, f, indent=2)

    def _load_history(self) -> list:
        """Load context history."""
        if HISTORY_FILE.exists():
            try:
                with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_history(self):
        """Save context history."""
        # Keep last 100 entries
        history = self.history[-100:]
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2)

    def switch_domain(self, target_domain: str, reason: str = "") -> Dict[str, Any]:
        """
        Switch between business and personal domains.

        Args:
            target_domain: 'business' or 'personal'
            reason: Reason for switching

        Returns:
            New context information
        """
        old_domain = self.current_context.get("domain")
        old_session = self.current_context.get("session_id")

        # Create new context
        new_context = {
            "domain": target_domain,
            "account": "default",
            "mode": "active",
            "switched_at": datetime.now().isoformat(),
            "session_id": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "previous_domain": old_domain,
            "previous_session": old_session,
            "switch_reason": reason
        }

        # Save to history
        self.history.append({
            "timestamp": datetime.now().isoformat(),
            "action": "domain_switch",
            "from_domain": old_domain,
            "to_domain": target_domain,
            "reason": reason,
            "session_id": old_session
        })
        self._save_history()

        # Update current context
        self.current_context = new_context
        self._save_current_context()

        return new_context

    def get_current_vault(self) -> Path:
        """Get the vault path for current domain."""
        domain = self.current_context.get("domain", "business")

        if domain == "personal":
            return PROJECT_ROOT / "AI_Employee_Vault_Personal"
        elif domain == "business":
            return PROJECT_ROOT / "AI_Employee_Vault_Business"
        else:
            return PROJECT_ROOT / "AI_Employee_Vault"  # Main vault

    def get_profile(self, account_name: str = "default") -> Optional[Dict[str, Any]]:
        """Get account profile information."""
        profile_file = ACCOUNTS_DIR / f"{account_name}.json"

        if profile_file.exists():
            try:
                with open(profile_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass

        # Return default profile
        return {
            "name": account_name,
            "domain": "business",
            "created_at": datetime.now().isoformat(),
            "settings": {}
        }

    def save_profile(self, account_name: str, profile: Dict[str, Any]):
        """Save account profile."""
        profile_file = ACCOUNTS_DIR / f"{account_name}.json"

        profile["updated_at"] = datetime.now().isoformat()

        with open(profile_file, 'w', encoding='utf-8') as f:
            json.dump(profile, f, indent=2)

    def switch_account(self, account_name: str) -> Dict[str, Any]:
        """Switch to a different account profile."""
        profile = self.get_profile(account_name)
        domain = profile.get("domain", "business")

        return self.switch_domain(domain, f"Account switch to {account_name}")

    def get_status(self) -> Dict[str, Any]:
        """Get current system status."""
        return {
            "current_domain": self.current_context.get("domain"),
            "current_session": self.current_context.get("session_id"),
            "active_vault": str(self.get_current_vault()),
            "switched_at": self.current_context.get("switched_at"),
            "total_switches": len([h for h in self.history if h.get("action") == "domain_switch"]),
            "recent_history": self.history[-10:] if len(self.history) > 10 else self.history
        }


# Convenience functions
def switch_to_business(reason: str = "") -> Dict:
    """Switch to business domain."""
    system = AccountSystem()
    return system.switch_domain("business", reason or "Switched to business mode")


def switch_to_personal(reason: str = "") -> Dict:
    """Switch to personal domain."""
    system = AccountSystem()
    return system.switch_domain("personal", reason or "Switched to personal mode")


def get_current_context() -> Dict:
    """Get current context."""
    system = AccountSystem()
    return system.current_context


def get_current_vault() -> Path:
    """Get vault path for current context."""
    system = AccountSystem()
    return system.get_current_vault()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Account System")
    parser.add_argument("--status", action="store_true", help="Show current status")
    parser.add_argument("--switch", type=str, choices=["business", "personal"], help="Switch domain")
    parser.add_argument("--reason", type=str, help="Reason for switching")
    args = parser.parse_args()

    system = AccountSystem()

    if args.status:
        status = system.get_status()
        print("[ACCOUNT_STATUS]")
        print(json.dumps(status, indent=2))
    elif args.switch:
        context = system.switch_domain(args.switch, args.reason or "")
        print(f"[SWITCHED] To {args.switch.upper()} mode")
        print(f"[SESSION] {context['session_id']}")
        print(f"[VAULT] {context['active_vault']}")
