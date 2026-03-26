#!/usr/bin/env python3
"""
Centralized Audit Logging System

Tracks all AI Employee actions, decisions, errors, and results.
Provides searchable audit trails and summary reports.
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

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
AUDIT_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Audit"
AUDIT_DIR.mkdir(parents=True, exist_ok=True)

# Audit files
ACTIONS_LOG = AUDIT_DIR / "actions.json"
DECISIONS_LOG = AUDIT_DIR / "decisions.json"
ERRORS_LOG = AUDIT_DIR / "errors.json"
SUMMARY_DIR = AUDIT_DIR / "summaries"
SUMMARY_DIR.mkdir(parents=True, exist_ok=True)


class AuditLogger:
    """Centralized audit logging for all AI Employee activities."""

    def __init__(self, component: str = "AI_Employee"):
        self.component = component
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    def log_action(self, action_type: str, details: Dict[str, Any],
                  result: str = "SUCCESS", metadata: Optional[Dict] = None):
        """Log an action taken by the system."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": self.session_id,
            "component": self.component,
            "action_type": action_type,
            "details": details,
            "result": result,
            "metadata": metadata or {}
        }

        self._append_log(ACTIONS_LOG, entry)
        return entry

    def log_decision(self, decision_type: str, context: Dict[str, Any],
                    decision: str, reasoning: str = ""):
        """Log an AI decision."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": self.session_id,
            "component": self.component,
            "decision_type": decision_type,
            "context": context,
            "decision": decision,
            "reasoning": reasoning
        }

        self._append_log(DECISIONS_LOG, entry)
        return entry

    def log_error(self, error_type: str, context: Dict[str, Any],
                 error_message: str, stack_trace: str = ""):
        """Log an error that occurred."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": self.session_id,
            "component": self.component,
            "error_type": error_type,
            "context": context,
            "error_message": error_message,
            "stack_trace": stack_trace
        }

        self._append_log(ERRORS_LOG, entry)
        return entry

    def _append_log(self, log_file: Path, entry: Dict):
        """Append entry to a log file."""
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry) + '\n')
        except Exception as e:
            print(f"[AUDIT_ERROR] Failed to write to {log_file}: {e}")

    def get_summary(self, hours: int = 24) -> Dict[str, Any]:
        """Get summary of recent activity."""
        from datetime import timedelta

        cutoff = datetime.now() - timedelta(hours=hours)
        summary = {
            "period": f"Last {hours} hours",
            "actions": self._count_entries_since(ACTIONS_LOG, cutoff),
            "decisions": self._count_entries_since(DECISIONS_LOG, cutoff),
            "errors": self._count_entries_since(ERRORS_LOG, cutoff)
        }

        # Add breakdown by result type
        summary["breakdown"] = self._get_breakdown(ACTIONS_LOG, cutoff)

        return summary

    def _count_entries_since(self, log_file: Path, cutoff: datetime) -> int:
        """Count log entries since cutoff time."""
        if not log_file.exists():
            return 0

        try:
            count = 0
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        try:
                            entry = json.loads(line)
                            if entry.get('timestamp', ''):
                                entry_time = datetime.fromisoformat(entry['timestamp'])
                                if entry_time >= cutoff:
                                    count += 1
                        except (json.JSONDecodeError, ValueError):
                            pass
            return count
        except Exception:
            return 0

    def _get_breakdown(self, log_file: Path, cutoff: datetime) -> Dict[str, int]:
        """Get breakdown of entries by result type."""
        breakdown = {"SUCCESS": 0, "FAILED": 0, "ERROR": 0, "OTHER": 0}

        if not log_file.exists():
            return breakdown

        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        try:
                            entry = json.loads(line)
                            if entry.get('timestamp', ''):
                                entry_time = datetime.fromisoformat(entry['timestamp'])
                                if entry_time >= cutoff:
                                    result = entry.get('result', 'OTHER')
                                    if result in breakdown:
                                        breakdown[result] += 1
                                    else:
                                        breakdown['OTHER'] += 1
                        except (json.JSONDecodeError, ValueError):
                            pass
        except Exception:
            pass

        return breakdown

    def generate_daily_summary(self):
        """Generate daily summary report."""
        summary = self.get_summary(hours=24)
        date_str = datetime.now().strftime("%Y-%m-%d")
        summary_file = SUMMARY_DIR / f"daily_{date_str}.json"

        summary["date"] = date_str
        summary["generated_at"] = datetime.now().isoformat()

        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)

        return summary_file


def log_action(action_type: str, details: Dict[str, Any],
               result: str = "SUCCESS", component: str = "AI_Employee"):
    """Convenience function to log an action."""
    logger = AuditLogger(component)
    return logger.log_action(action_type, details, result)


def log_decision(decision_type: str, context: Dict[str, Any],
                 decision: str, component: str = "AI_Employee"):
    """Convenience function to log a decision."""
    logger = AuditLogger(component)
    return logger.log_decision(decision_type, context, decision)


def log_error(error_type: str, context: Dict[str, Any],
              error_message: str, component: str = "AI_Employee"):
    """Convenience function to log an error."""
    logger = AuditLogger(component)
    return logger.log_error(error_type, context, error_message)


def get_audit_summary(hours: int = 24) -> Dict[str, Any]:
    """Get audit summary for the last N hours."""
    logger = AuditLogger()
    return logger.get_summary(hours)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Audit Logging System")
    parser.add_argument("--summary", type=int, default=24, help="Summary period in hours")
    parser.add_argument("--daily", action="store_true", help="Generate daily summary")
    args = parser.parse_args()

    logger = AuditLogger()

    if args.daily:
        summary_file = logger.generate_daily_summary()
        print(f"[DAILY_SUMMARY] Generated: {summary_file}")
    else:
        summary = logger.get_summary(args.summary)
        print("[AUDIT_SUMMARY]")
        print(json.dumps(summary, indent=2))
