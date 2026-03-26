#!/usr/bin/env python3
"""
Centralized Application Logger for AI Employee.

Provides structured logging for all components with:
- Multiple log files (app.log, error.log, social.log)
- Rotating file handlers
- Structured error responses
- Fail-safe logging system

Usage:
    from scripts.app_logger import get_logger
    logger = get_logger("component_name")
    logger.info("Message")
    logger.error("Error", extra={"context": "data"})
"""

import os
import sys
import json
import logging
import traceback
from datetime import datetime
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Any, Optional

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
LOGS_DIR = PROJECT_ROOT / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Log file paths
APP_LOG = LOGS_DIR / "app.log"
ERROR_LOG = LOGS_DIR / "error.log"
SOCIAL_LOG = LOGS_DIR / "social.log"
AUDIT_LOG = LOGS_DIR / "audit.log"

# Maximum log file size (10MB)
MAX_LOG_SIZE = 10 * 1024 * 1024
# Keep 5 backup logs
BACKUP_COUNT = 5


class StructuredFormatter(logging.Formatter):
    """Custom formatter for structured log output."""

    def format(self, record: logging.LogRecord) -> str:
        # Create structured log entry
        log_entry = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Add extra fields if present
        if hasattr(record, 'context'):
            log_entry['context'] = record.context

        if hasattr(record, 'error_code'):
            log_entry['error_code'] = record.error_code

        # Add exception info if present
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)

        return json.dumps(log_entry)


class FailSafeHandler(logging.Handler):
    """Handler that never fails - if logging fails, it prints to stderr."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            # Try to write to file
            if hasattr(self, 'stream') and self.stream:
                self.stream.write(msg + '\n')
                self.stream.flush()
        except Exception:
            # Last resort: print to stderr
            print(f"[LOG_ERROR] {record.getMessage()}", file=sys.stderr)


def setup_loggers() -> dict[str, logging.Logger]:
    """Set up all loggers with rotating file handlers."""

    loggers = {}

    # Main application logger
    app_logger = logging.getLogger("app")
    app_logger.setLevel(logging.INFO)

    app_handler = RotatingFileHandler(
        APP_LOG,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT,
        encoding='utf-8'
    )
    app_handler.setFormatter(logging.Formatter(
        '%(asctime)s | %(levelname)s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    ))
    app_logger.addHandler(app_handler)

    # Console handler for app logger
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter(
        '%(asctime)s | %(levelname)s | %(message)s',
        datefmt='%H:%M:%S'
    ))
    app_logger.addHandler(console_handler)

    loggers['app'] = app_logger

    # Error logger
    error_logger = logging.getLogger("error")
    error_logger.setLevel(logging.ERROR)

    error_handler = RotatingFileHandler(
        ERROR_LOG,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT,
        encoding='utf-8'
    )
    error_handler.setFormatter(StructuredFormatter())
    error_logger.addHandler(error_handler)

    loggers['error'] = error_logger

    # Social media logger
    social_logger = logging.getLogger("social")
    social_logger.setLevel(logging.INFO)

    social_handler = RotatingFileHandler(
        SOCIAL_LOG,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT,
        encoding='utf-8'
    )
    social_handler.setFormatter(logging.Formatter(
        '[%(asctime)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    ))
    social_logger.addHandler(social_handler)

    loggers['social'] = social_logger

    # Audit logger
    audit_logger = logging.getLogger("audit")
    audit_logger.setLevel(logging.INFO)

    audit_handler = RotatingFileHandler(
        AUDIT_LOG,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT,
        encoding='utf-8'
    )
    audit_handler.setFormatter(StructuredFormatter())
    audit_logger.addHandler(audit_handler)

    loggers['audit'] = audit_logger

    return loggers


# Initialize loggers
_loggers = setup_loggers()


def get_logger(name: str = "app") -> logging.Logger:
    """
    Get a logger instance.

    Args:
        name: Logger name (app, error, social, audit, or any custom name)

    Returns:
        Logger instance
    """
    if name in _loggers:
        return _loggers[name]

    # Create custom logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    handler = RotatingFileHandler(
        LOGS_DIR / f"{name}.log",
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT,
        encoding='utf-8'
    )
    handler.setFormatter(logging.Formatter(
        '%(asctime)s | %(levelname)s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    ))
    logger.addHandler(handler)

    _loggers[name] = logger
    return logger


def log_error(error: Exception, context: dict[str, Any] = None,
              component: str = "app") -> None:
    """
    Log an error with full context.

    Args:
        error: The exception that occurred
        context: Additional context information
        component: Component name for the error
    """
    error_logger = _loggers['error']

    error_context = {
        "component": component,
        "error_type": type(error).__name__,
        "error_message": str(error),
        "traceback": traceback.format_exc()
    }

    if context:
        error_context['context'] = context

    error_logger.error(
        f"{type(error).__name__}: {error}",
        extra={"context": error_context},
        exc_info=True
    )


def log_social_post(platform: str, content: str, status: str,
                    url: str = "", extra: str = "") -> None:
    """
    Log social media post.

    Args:
        platform: Platform name (LinkedIn, Twitter, etc.)
        content: Post content
        status: Success or failure status
        url: Post URL (if successful)
        extra: Additional information
    """
    social_logger = _loggers['social']

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content_preview = content[:100] + "..." if len(content) > 100 else content

    log_entry = f"[{timestamp}] Platform: {platform} | Status: {status} | Content: {content_preview}"

    if url:
        log_entry += f" | URL: {url}"

    if extra:
        log_entry += f" | {extra}"

    social_logger.info(log_entry)


def log_audit(action: str, actor: str, target: str,
              result: str, details: dict[str, Any] = None) -> None:
    """
    Log an audit event.

    Args:
        action: Action performed
        actor: Who performed the action
        target: Target of the action
        result: Result of the action
        details: Additional details
    """
    audit_logger = _loggers['audit']

    audit_entry = {
        "timestamp": datetime.now().isoformat(),
        "action": action,
        "actor": actor,
        "target": target,
        "result": result,
        "details": details or {}
    }

    audit_logger.info(json.dumps(audit_entry))


def get_error_summary(hours: int = 24) -> dict[str, Any]:
    """
    Get error summary for the last N hours.

    Args:
        hours: Number of hours to look back

    Returns:
        Dict with error counts and types
    """
    from datetime import timedelta

    cutoff = datetime.now() - timedelta(hours=hours)
    summary = {
        "period": f"Last {hours} hours",
        "total_errors": 0,
        "by_type": {},
        "by_component": {}
    }

    if not ERROR_LOG.exists():
        return summary

    try:
        with open(ERROR_LOG, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    entry_time = datetime.fromisoformat(entry.get('timestamp', ''))

                    if entry_time >= cutoff:
                        summary['total_errors'] += 1

                        error_type = entry.get('context', {}).get('error_type', 'Unknown')
                        summary['by_type'][error_type] = summary['by_type'].get(error_type, 0) + 1

                        component = entry.get('context', {}).get('component', 'Unknown')
                        summary['by_component'][component] = summary['by_component'].get(component, 0) + 1

                except (json.JSONDecodeError, ValueError, KeyError):
                    continue

    except Exception:
        pass

    return summary


def cleanup_old_logs(days_to_keep: int = 30) -> int:
    """
    Clean up log files older than specified days.

    Args:
        days_to_keep: Number of days to keep logs

    Returns:
        Number of files deleted
    """
    from datetime import timedelta

    cutoff = datetime.now() - timedelta(days=days_to_keep)
    deleted = 0

    for log_file in LOGS_DIR.glob("*.log.*"):  # Backup files
        try:
            file_time = datetime.fromtimestamp(log_file.stat().st_mtime)
            if file_time < cutoff:
                log_file.unlink()
                deleted += 1
        except Exception:
            pass

    return deleted


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Application Logger")
    parser.add_argument("--summary", type=int, default=24, help="Error summary period (hours)")
    parser.add_argument("--cleanup", type=int, help="Cleanup logs older than N days")
    args = parser.parse_args()

    if args.cleanup:
        deleted = cleanup_old_logs(args.cleanup)
        print(f"[CLEANUP] Deleted {deleted} old log files")

    summary = get_error_summary(args.summary)
    print("[ERROR_SUMMARY]")
    print(json.dumps(summary, indent=2))
