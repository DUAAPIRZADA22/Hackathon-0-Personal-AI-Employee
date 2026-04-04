#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Security Module - Platinum Tier
================================
Provides DRY_RUN mode and rate limiting for AI Employee actions

USAGE:
    from security import (
        is_dry_run, rate_limit_check,
        log_action, require_approval
    )

    if is_dry_run():
        logger.info("Would send email")
    else:
        send_email()

ENVIRONMENT VARIABLES:
    DRY_RUN=true                    # Enable dry run mode
    RATE_LIMIT_EMAIL=10             # Max emails per hour
    RATE_LIMIT_PAYMENT=3            # Max payments per hour
    RATE_LIMIT_POST=5               # Max social posts per hour
"""

import os
import sys
import json
import time
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
AUDIT_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Logs" / "Audit"
RATE_LIMIT_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Logs" / "RateLimits"
AUDIT_DIR.mkdir(parents=True, exist_ok=True)
RATE_LIMIT_DIR.mkdir(parents=True, exist_ok=True)

# Setup logging
logger = logging.getLogger(__name__)


# ============================================================================
# DRY RUN MODE
# ============================================================================

def is_dry_run() -> bool:
    """Check if DRY_RUN mode is enabled."""
    return os.environ.get("DRY_RUN", "false").lower() in ("true", "1", "yes", "on")


def log_dry_run(action: str, details: Dict) -> None:
    """Log a dry run action."""
    logger.info(f"[DRY RUN] Would execute: {action}")
    logger.info(f"  Details: {json.dumps(details, indent=2, default=str)}")


# ============================================================================
# RATE LIMITING
# ============================================================================

class RateLimiter:
    """Rate limiter for actions."""

    def __init__(self, action_type: str, max_per_hour: int):
        self.action_type = action_type
        self.max_per_hour = max_per_hour
        self.state_file = RATE_LIMIT_DIR / f"{action_type}.json"

    def get_limit(self) -> int:
        """Get rate limit from env or use default."""
        env_key = f"RATE_LIMIT_{self.action_type.upper()}"
        return int(os.environ.get(env_key, self.max_per_hour))

    def get_state(self) -> Dict:
        """Load rate limit state."""
        if self.state_file.exists():
            try:
                return json.loads(self.state_file.read_text())
            except:
                pass
        return {"actions": []}

    def save_state(self, state: Dict) -> None:
        """Save rate limit state."""
        self.state_file.write_text(json.dumps(state, indent=2))

    def check(self) -> tuple[bool, str]:
        """Check if action is allowed under rate limit."""
        limit = self.get_limit()
        state = self.get_state()
        now = datetime.now()
        hour_ago = now - timedelta(hours=1)

        # Clean old actions
        state["actions"] = [
            a for a in state["actions"]
            if datetime.fromisoformat(a["timestamp"]) > hour_ago
        ]

        # Check limit
        if len(state["actions"]) >= limit:
            return False, f"Rate limit exceeded: {len(state['actions'])}/{limit} per hour"

        # Record this action
        state["actions"].append({
            "timestamp": now.isoformat(),
            "dry_run": is_dry_run()
        })
        self.save_state(state)

        return True, f"Action allowed: {len(state['actions'])}/{limit} per hour"

    def reset(self) -> None:
        """Reset rate limit state."""
        if self.state_file.exists():
            self.state_file.unlink()


def rate_limit_check(action_type: str) -> tuple[bool, str]:
    """Check rate limit for an action type."""
    limits = {
        "email": 10,
        "payment": 3,
        "post": 5,
        "whatsapp": 20,
        "linkedin": 5,
        "twitter": 5,
    }

    max_per_hour = limits.get(action_type, 10)
    limiter = RateLimiter(action_type, max_per_hour)
    return limiter.check()


# ============================================================================
# AUDIT LOGGING
# ============================================================================

def log_action(
    action_type: str,
    target: str,
    parameters: Dict,
    approval_status: str = "approved",
    approved_by: str = "claude_code",
    result: str = "success"
) -> None:
    """Log action in required JSON format for Platinum Tier."""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "action_type": action_type,
        "actor": "claude_code",
        "target": target,
        "parameters": parameters,
        "approval_status": approval_status,
        "approved_by": approved_by,
        "result": result,
        "dry_run": is_dry_run()
    }

    # Write to dated log file
    log_file = AUDIT_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.json"

    # Append to log file
    with open(log_file, 'a') as f:
        f.write(json.dumps(log_entry) + '\n')

    logger.info(f"Audit log: {action_type} -> {target} ({result})")


def rotate_logs(days: int = 90) -> None:
    """Remove audit logs older than specified days."""
    cutoff = datetime.now() - timedelta(days=days)

    for log_file in AUDIT_DIR.glob("*.json"):
        try:
            mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
            if mtime < cutoff:
                log_file.unlink()
                logger.info(f"Rotated old audit log: {log_file.name}")
        except Exception as e:
            logger.warning(f"Could not rotate log {log_file}: {e}")


# ============================================================================
# APPROVAL SYSTEM
# ============================================================================

def require_approval(action_type: str, target: str) -> tuple[bool, str]:
    """
    Check if action requires human approval.

    Returns:
        (can_proceed, message)
    """
    # Actions that always require approval
    requires_approval = {
        "payment",
        "delete",
        "email",  # Optional: can be enabled
    }

    # Check if action type requires approval
    if action_type in requires_approval:
        approval_file = (
            PROJECT_ROOT /
            "AI_Employee_Vault" /
            "Approved" /
            f"{action_type}_{target.replace('/', '_')}.approved"
        )

        if approval_file.exists():
            return True, "Approval found"
        else:
            return False, f"Requires approval: Create {approval_file}"

    return True, "Auto-approved"


# ============================================================================
# DECORATORS
# ============================================================================

def dry_run_decorator(action_type: str):
    """Decorator to add dry run and rate limiting to functions."""
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            # Check dry run
            if is_dry_run():
                log_dry_run(action_type, {
                    "args": args,
                    "kwargs": kwargs
                })
                log_action(
                    action_type=action_type,
                    target=str(args[0]) if args else "unknown",
                    parameters=kwargs,
                    result="dry_run"
                )
                return {"success": True, "dry_run": True}

            # Check rate limit
            allowed, message = rate_limit_check(action_type)
            if not allowed:
                logger.warning(f"Rate limit: {message}")
                log_action(
                    action_type=action_type,
                    target=str(args[0]) if args else "unknown",
                    parameters=kwargs,
                    result="rate_limited"
                )
                return {"success": False, "error": message}

            # Execute function
            try:
                result = func(*args, **kwargs)
                log_action(
                    action_type=action_type,
                    target=str(args[0]) if args else "unknown",
                    parameters=kwargs,
                    result="success"
                )
                return result
            except Exception as e:
                log_action(
                    action_type=action_type,
                    target=str(args[0]) if args else "unknown",
                    parameters=kwargs,
                    result=f"error: {e}"
                )
                raise

        return wrapper
    return decorator


# ============================================================================
# CLI HELPER
# ============================================================================

def print_security_status():
    """Print current security settings."""
    print()
    print("=" * 50)
    print("  SECURITY STATUS - PLATINUM TIER")
    print("=" * 50)
    print()
    print(f"  DRY_RUN:        {is_dry_run()}")
    print(f"  RATE_LIMIT_EMAIL:   {os.environ.get('RATE_LIMIT_EMAIL', 10)}")
    print(f"  RATE_LIMIT_PAYMENT: {os.environ.get('RATE_LIMIT_PAYMENT', 3)}")
    print(f"  RATE_LIMIT_POST:    {os.environ.get('RATE_LIMIT_POST', 5)}")
    print()
    print(f"  Audit Dir:      {AUDIT_DIR}")
    print(f"  Rate Limit Dir: {RATE_LIMIT_DIR}")
    print()

    # Count audit entries today
    today_log = AUDIT_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.json"
    if today_log.exists():
        count = len(today_log.read_text().strip().split('\n'))
        print(f"  Actions Today:  {count}")
    print()


if __name__ == "__main__":
    print_security_status()
