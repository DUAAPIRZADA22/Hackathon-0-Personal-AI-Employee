#!/usr/bin/env python3
"""
Scheduler Integration for AI Employee.

Manages automated task execution with cron/Task Scheduler integration.
- Automatically runs pending tasks
- Retries failed jobs
- Tracks execution history
- Supports both cron (Linux/Mac) and Task Scheduler (Windows)

Usage:
    python scripts/scheduler_integration.py --run-once
    python scripts/scheduler_integration.py --daemon
    python scripts/scheduler_integration.py --setup-cron
    python scripts/scheduler_integration.py --setup-taskscheduler
"""

import os
import sys
import json
import time
import platform
import subprocess
import argparse
from datetime import datetime, timedelta
from pathlib import Path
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

# Import app logger
from scripts.app_logger import get_logger, log_error, log_audit

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
INBOX_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Inbox"
NEEDS_ACTION_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Needs_Action"
DONE_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Done"
ERRORS_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Errors"

SCHEDULER_LOG = PROJECT_ROOT / "logs" / "scheduler.log"
EXECUTION_DB = PROJECT_ROOT / "logs" / "scheduler_executions.json"

SCAN_INTERVAL = 5 * 60  # 5 minutes
RETRY_DELAY = 15 * 60  # 15 minutes before retry
MAX_RETRIES = 3

logger = get_logger("scheduler")


class SchedulerIntegration:
    """Manage scheduled task execution."""

    def __init__(self):
        self.executions = self._load_executions()
        self.running = True

    def _load_executions(self) -> dict:
        """Load execution database."""
        if EXECUTION_DB.exists():
            try:
                with open(EXECUTION_DB, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load executions: {e}")
        return {"executions": [], "last_cleanup": None}

    def _save_executions(self):
        """Save execution database."""
        try:
            with open(EXECUTION_DB, 'w', encoding='utf-8') as f:
                json.dump(self.executions, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save executions: {e}")

    def _add_execution(self, task_name: str, status: str, error: str = ""):
        """Add execution record."""
        execution = {
            "timestamp": datetime.now().isoformat(),
            "task": task_name,
            "status": status,
            "error": error
        }
        self.executions["executions"].append(execution)

        # Keep only last 1000 executions
        if len(self.executions["executions"]) > 1000:
            self.executions["executions"] = self.executions["executions"][-1000:]

        self._save_executions()

    def _get_retry_count(self, task_name: str) -> int:
        """Get number of retries for a task."""
        return sum(1 for e in self.executions["executions"]
                  if e["task"] == task_name and e["status"] == "FAILED")

    def _should_retry(self, task_name: str) -> bool:
        """Check if task should be retried."""
        retry_count = self._get_retry_count(task_name)

        if retry_count >= MAX_RETRIES:
            return False

        # Check last failure time
        for execution in reversed(self.executions["executions"]):
            if execution["task"] == task_name and execution["status"] == "FAILED":
                last_failure = datetime.fromisoformat(execution["timestamp"])
                if datetime.now() - last_failure > timedelta(seconds=RETRY_DELAY):
                    return True
                return False

        return True

    def scan_and_execute(self) -> dict[str, int]:
        """Scan for tasks and execute them."""
        logger.info("[SCAN] Starting task scan")

        results = {
            "processed": 0,
            "succeeded": 0,
            "failed": 0,
            "retried": 0
        }

        # Process Inbox
        inbox_files = list(INBOX_DIR.glob("*.md"))
        for task_file in inbox_files:
            try:
                logger.info(f"[PROCESSING] {task_file.name}")
                result = self._process_task(task_file)

                results["processed"] += 1
                if result["success"]:
                    results["succeeded"] += 1
                else:
                    results["failed"] += 1

                    # Check if we should retry
                    if self._should_retry(task_file.stem):
                        logger.info(f"[RETRY] Scheduling retry for {task_file.name}")
                        self._schedule_retry(task_file)
                        results["retried"] += 1

            except Exception as e:
                logger.error(f"[ERROR] Processing {task_file.name}: {e}")
                log_error(e, {"task_file": str(task_file)})
                results["failed"] += 1

        # Process Needs_Action (plans ready to execute)
        plan_files = list(NEEDS_ACTION_DIR.glob("Plan_*.md"))
        for plan_file in plan_files:
            # Check if plan is ready to execute
            content = plan_file.read_text(encoding='utf-8')
            if "Status: EXECUTE" in content or "execute" in content.lower():
                try:
                    logger.info(f"[EXECUTING_PLAN] {plan_file.name}")
                    result = self._execute_plan(plan_file)

                    results["processed"] += 1
                    if result["success"]:
                        results["succeeded"] += 1
                    else:
                        results["failed"] += 1

                except Exception as e:
                    logger.error(f"[ERROR] Executing {plan_file.name}: {e}")
                    log_error(e, {"plan_file": str(plan_file)})
                    results["failed"] += 1

        logger.info(f"[SCAN_COMPLETE] Processed: {results['processed']}, "
                   f"Succeeded: {results['succeeded']}, Failed: {results['failed']}")

        return results

    def _process_task(self, task_file: Path) -> dict[str, Any]:
        """Process a single task file."""
        # Use task handler to process
        task_handler_script = PROJECT_ROOT / ".claude" / "skills" / "task-handler" / "scripts" / "task_handler.py"

        if task_handler_script.exists():
            try:
                result = subprocess.run(
                    [sys.executable, str(task_handler_script), str(task_file), "--action", "plan"],
                    capture_output=True,
                    timeout=120,
                    cwd=str(PROJECT_ROOT)
                )

                if result.returncode == 0:
                    self._add_execution(task_file.stem, "SUCCESS")
                    log_audit("task_processed", "scheduler", str(task_file), "success")
                    return {"success": True}
                else:
                    error = result.stderr.decode() if result.stderr else "Unknown error"
                    self._add_execution(task_file.stem, "FAILED", error)
                    return {"success": False, "error": error}

            except subprocess.TimeoutExpired:
                self._add_execution(task_file.stem, "FAILED", "Timeout")
                return {"success": False, "error": "Timeout"}

        # Fallback: create plan directly
        try:
            content = task_file.read_text(encoding='utf-8')
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            plan_name = f"Plan_{timestamp}.md"
            plan_path = NEEDS_ACTION_DIR / plan_name

            plan_content = f"""# Plan: {task_file.stem}

## Original Task
{content[:500]}{'...' if len(content) > 500 else ''}

## Objective
Process and complete the task from Inbox.

## Steps
1. Analyze task requirements
2. Execute required actions
3. Validate results
4. Complete task

## Progress
- [ ] Step 1: Analyze task requirements
- [ ] Step 2: Execute required actions
- [ ] Step 3: Validate results
- [ ] Step 4: Complete task

## Status
PENDING

---
*Created by Scheduler*
*Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

            plan_path.write_text(plan_content, encoding='utf-8')

            # Move original task
            task_file.rename(DONE_DIR / task_file.name)

            self._add_execution(task_file.stem, "SUCCESS")
            return {"success": True}

        except Exception as e:
            self._add_execution(task_file.stem, "FAILED", str(e))
            return {"success": False, "error": str(e)}

    def _execute_plan(self, plan_file: Path) -> dict[str, Any]:
        """Execute a plan file."""
        task_handler_script = PROJECT_ROOT / ".claude" / "skills" / "task-handler" / "scripts" / "task_handler.py"

        if task_handler_script.exists():
            try:
                result = subprocess.run(
                    [sys.executable, str(task_handler_script), str(plan_file), "--action", "execute"],
                    capture_output=True,
                    timeout=300,
                    cwd=str(PROJECT_ROOT)
                )

                if result.returncode == 0:
                    self._add_execution(plan_file.stem, "SUCCESS")
                    log_audit("plan_executed", "scheduler", str(plan_file), "success")
                    return {"success": True}
                else:
                    error = result.stderr.decode() if result.stderr else "Unknown error"
                    self._add_execution(plan_file.stem, "FAILED", error)
                    return {"success": False, "error": error}

            except subprocess.TimeoutExpired:
                self._add_execution(plan_file.stem, "FAILED", "Timeout")
                return {"success": False, "error": "Timeout"}

        return {"success": False, "error": "Task handler not found"}

    def _schedule_retry(self, task_file: Path):
        """Schedule a task for retry."""
        # Move to Needs_Action with RETRY status
        retry_file = NEEDS_ACTION_DIR / f"RETRY_{task_file.name}"
        task_file.rename(retry_file)

        # Add retry note
        content = retry_file.read_text(encoding='utf-8')
        content = f"# RETRY ({self._get_retry_count(task_file.stem) + 1}/{MAX_RETRIES})\n\n" + content
        retry_file.write_text(content, encoding='utf-8')

    def run_daemon(self):
        """Run continuously as a daemon."""
        logger.info(f"[DAEMON_START] Platform: {platform.system()}")
        logger.info(f"[DAEMON_START] Scan interval: {SCAN_INTERVAL}s")

        try:
            while self.running:
                results = self.scan_and_execute()

                # Log summary
                if results["processed"] > 0:
                    logger.info(f"[CYCLE_SUMMARY] Processed: {results['processed']}, "
                               f"Succeeded: {results['succeeded']}, Failed: {results['failed']}")

                # Wait for next scan
                logger.debug(f"[SLEEPING] Waiting {SCAN_INTERVAL}s")
                time.sleep(SCAN_INTERVAL)

        except KeyboardInterrupt:
            logger.info("[DAEMON_STOP] Stopped by user")
        except Exception as e:
            logger.error(f"[DAEMON_ERROR] {e}")
            log_error(e)


def setup_cron() -> str:
    """Generate cron entry for Unix-like systems."""
    project_path = str(PROJECT_ROOT)
    python_exec = sys.executable
    script_path = str(PROJECT_ROOT / "scripts" / "scheduler_integration.py")

    cron_entry = f"*/5 * * * * cd {project_path} && {python_exec} {script_path} --run-once >> {SCHEDULER_LOG} 2>&1\n"

    return cron_entry


def setup_taskscheduler() -> str:
    """Generate PowerShell script for Windows Task Scheduler."""
    project_path = str(PROJECT_ROOT)
    python_exec = sys.executable
    script_path = str(PROJECT_ROOT / "scripts" / "scheduler_integration.py")

    ps_script = f'''
# PowerShell script to create Windows Task Scheduler job for AI Employee

$Action = New-ScheduledTaskAction -Execute "{python_exec}" -Argument "{script_path} --run-once" -WorkingDirectory "{project_path}"
$Trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration ([TimeSpan]::MaxValue)
$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Highest
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
$Task = New-ScheduledTask -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "AI Employee Scheduler"

Register-ScheduledTask -TaskName "AI_Employee" -InputObject $Task -Force

Write-Host "AI Employee Scheduler task created successfully."
Write-Host "To view: Get-ScheduledTask -TaskName 'AI_Employee'"
Write-Host "To run manually: Start-ScheduledTask -TaskName 'AI_Employee'"
Write-Host "To remove: Unregister-ScheduledTask -TaskName 'AI_Employee'"
'''

    return ps_script


def main():
    parser = argparse.ArgumentParser(description="Scheduler Integration for AI Employee")
    parser.add_argument("--run-once", action="store_true", help="Run single scan and exit")
    parser.add_argument("--daemon", action="store_true", help="Run continuously")
    parser.add_argument("--setup-cron", action="store_true", help="Show cron entry")
    parser.add_argument("--setup-taskscheduler", action="store_true", help="Generate Task Scheduler script")
    args = parser.parse_args()

    scheduler = SchedulerIntegration()

    if args.setup_cron:
        print("=" * 60)
        print("CRON ENTRY")
        print("=" * 60)
        print()
        print("Add this line to your crontab (crontab -e):")
        print()
        print(setup_cron())
        print()
        print("=" * 60)

    elif args.setup_taskscheduler:
        ps_script = setup_taskscheduler()
        script_path = PROJECT_ROOT / "setup_scheduler.ps1"
        script_path.write_text(ps_script, encoding='utf-8')

        print("=" * 60)
        print("WINDOWS TASK SCHEDULER")
        print("=" * 60)
        print()
        print(f"PowerShell script created: {script_path}")
        print()
        print("To install, run PowerShell as Administrator and execute:")
        print(f"  Set-ExecutionPolicy RemoteSigned -Scope Process")
        print(f"  . {script_path}")
        print()
        print("Or manually:")
        print("1. Open Task Scheduler")
        print("2. Create Basic Task -> Name: 'AI_Employee'")
        print("3. Trigger: Daily, repeat every 5 minutes")
        print("4. Action: Start program")
        print(f"   Program: {sys.executable}")
        print(f"   Arguments: scripts\\scheduler_integration.py --run-once")
        print(f"   Start in: {PROJECT_ROOT}")
        print()
        print("=" * 60)

    elif args.run_once:
        results = scheduler.scan_and_execute()
        print(f"[RESULTS] Processed: {results['processed']}, Succeeded: {results['succeeded']}, Failed: {results['failed']}")

    elif args.daemon:
        scheduler.run_daemon()

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
