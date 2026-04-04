#!/usr/bin/env python3
"""
AI Employee - System Health Watchdog

Monitors the health of the AI Employee system by:
1. Checking if orchestrator.py and watcher scripts are running
2. Automatically restarting stopped processes
3. Logging system status every 5 minutes to /Vault/Logs/system_health.md

USAGE:
    python watchdog.py [--check-only|--status|--once]
    python watchdog.py --daemon    # Run continuously (every 5 min)

CRON SETUP:
    # Add to crontab for 5-minute intervals:
    */5 * * * * cd /path/to/AI_Employee && python watchdog.py --daemon >> logs/watchdog.log 2>&1

PM2 SETUP:
    # Add to ecosystem.config.js or run separately:
    pm2 start watchdog.json --name ai-employee-watchdog
"""

import os
import sys
import json
import time
import signal
import subprocess
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional

# ============================================
# CONFIGURATION
# ============================================

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Log directory
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "watchdog.log"
HEALTH_LOG_FILE = PROJECT_ROOT / "AI_Employee_Vault" / "Logs" / "system_health.md"

# Health check interval (5 minutes)
CHECK_INTERVAL = 5 * 60  # seconds

# Process definitions to monitor
PROCESSES = [
    {
        "name": "Orchestrator",
        "script": "run_ai_employee.py",
        "args": ["--daemon"],
        "dir": "scripts",
        "description": "Main AI Employee orchestrator",
        "critical": True
    },
    {
        "name": "Gmail Watcher",
        "script": "watch_gmail.py",
        "args": ["--once"],
        "dir": "scripts",
        "description": "Gmail IMAP watcher",
        "critical": True
    },
    {
        "name": "File Watcher",
        "script": "watch_inbox.py",
        "args": ["--once"],
        "dir": "scripts",
        "description": "Vault file system watcher",
        "critical": False
    },
    {
        "name": "Ralph Wiggum Loop",
        "script": "ralph_wiggum_loop.py",
        "args": ["--daemon"],
        "dir": "scripts",
        "description": "Autonomous task chaining",
        "critical": False
    },
    {
        "name": "Scheduler Integration",
        "script": "scheduler_integration.py",
        "args": ["--daemon"],
        "dir": "scripts",
        "description": "Background scheduler",
        "critical": False
    }
]

# ============================================
# LOGGING SETUP
# ============================================

LOG_DIR.mkdir(parents=True, exist_ok=True)
HEALTH_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

def log(message: str, level: str = "INFO") -> None:
    """Log message to both watchdog.log and system_health.md"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Log to watchdog.log
    log_entry = f"[{timestamp}] [{level}] {message}"

    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_entry + '\n')

    # Also print to console
    print(log_entry)

    # Critical errors also log to system_health.md
    if level in ["ERROR", "CRITICAL"]:
        append_health_log(message, level)


def append_health_log(message: str, level: str = "INFO") -> None:
    """Append entry to system_health.md"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    log_entry = f"### [{timestamp}] {level}\n{message}\n\n"

    with open(HEALTH_LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_entry)


def update_health_header() -> None:
    """Update the header of system_health.md with current status"""
    status = get_system_status()

    header = f"""# AI Employee System Health Log

**Last Updated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Check Interval:** Every 5 minutes
**Uptime:** {calculate_uptime()}

---

## Current Status

| Component | Status | PIDs |
|-----------|--------|------|
| Orchestrator | {status['orchestrator']} | {status['orchestrator_pids']} |
| Gmail Watcher | {status['gmail_watcher']} | {status['gmail_watcher_pids']} |
| File Watcher | {status['file_watcher']} | {status['file_watcher_pids']} |
| Ralph Wiggum | {status['ralph_wiggum']} | {status['ralph_wiggum_pids']} |
| Scheduler | {status['scheduler']} | {status['scheduler_pids']} |

**Overall:** {status['overall']}

---

## Process Descriptions

- **Orchestrator**: Main AI Employee orchestrator (runs continuously)
- **Gmail Watcher**: Monitors Gmail for new emails (runs periodically)
- **File Watcher**: Monitors vault Inbox for new tasks (runs periodically)
- **Ralph Wiggum**: Autonomous task chaining (runs continuously)
- **Scheduler**: Background task scheduler (runs continuously)

---

## Recent Activity

See log entries below for detailed activity history.

---

*This log is maintained by the AI Employee watchdog system*
"""

    # Write header
    with open(HEALTH_LOG_FILE, 'w', encoding='utf-8') as f:
        f.write(header)


def calculate_uptime() -> str:
    """Calculate system uptime based on watchdog start time"""
    # Try to get system uptime
    try:
        if Path("/proc/uptime").exists():
            with open("/proc/uptime", "r") as f:
                uptime_seconds = float(f.read().split()[0])

                days = int(uptime_seconds // 86400)
                hours = int((uptime_seconds % 86400) // 3600)
                minutes = int((uptime_seconds % 3600) // 60)

                if days > 0:
                    return f"{days}d {hours}h {minutes}m"
                elif hours > 0:
                    return f"{hours}h {minutes}m"
                else:
                    return f"{minutes}m"
    except Exception:
        pass

    # Fallback: check watchdog log for first entry
    try:
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            first_line = f.readline()
            if first_line:
                start_time_str = first_line.split(']')[0].strip('[')
                start_time = datetime.fromisoformat(start_time_str)
                uptime = datetime.now() - start_time
                return str(uptime).split('.')[0]
    except Exception:
        pass

    return "Unknown"


# ============================================
# PROCESS MONITORING
# ============================================

def is_process_running(script_name: str) -> bool:
    """Check if a Python script is currently running."""
    try:
        # Use pgrep to find matching processes
        result = subprocess.run(
            ['pgrep', '-f', f'python.*{script_name}'],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except Exception:
        return False


def get_process_pids(script_name: str) -> List[str]:
    """Get list of PIDs for a given script name."""
    try:
        result = subprocess.run(
            ['pgrep', '-f', f'python.*{script_name}'],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            # Parse PIDs from pgrep output (format: "pid command")
            pids = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    pid = line.split()[0]
                    pids.append(pid)
            return pids
        return []
    except Exception:
        return []


def check_process(process_config: Dict) -> Dict[str, Any]:
    """Check status of a single process."""
    script_name = process_config["script"]

    running = is_process_running(script_name)
    pids = get_process_pids(script_name)

    return {
        "name": process_config["name"],
        "running": running,
        "pids": pids,
        "critical": process_config["critical"]
    }


def restart_process(process_config: Dict) -> Dict[str, Any]:
    """Restart a stopped process."""
    script_path = PROJECT_ROOT / process_config["dir"] / process_config["script"]

    log(f"Restarting {process_config['name']}...", "INFO")

    try:
        # Build command with arguments
        cmd = [sys.executable, str(script_path)]
        cmd.extend(process_config.get("args", []))

        # Start process in background
        if process_config.get("dir"):
            cmd.extend(["--cwd", str(PROJECT_ROOT / process_config["dir"])])

        # Start the process
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            cwd=str(PROJECT_ROOT)
        )

        # Give it a moment to start
        time.sleep(2)

        # Check if it's running
        if process.poll() is None:  # Still running
            log(f"Successfully restarted {process_config['name']}", "INFO")
            append_health_log(f"[OK] Restarted {process_config['name']}", "SUCCESS")
            return {
                "success": True,
                "name": process_config["name"],
                "pid": process.pid
            }
        else:
            log(f"Failed to restart {process_config['name']} (process exited)", "ERROR")
            append_health_log(f"[FAIL] Failed to restart {process_config['name']}", "ERROR")
            return {
                "success": False,
                "name": process_config["name"],
                "error": "Process exited immediately"
            }

    except Exception as e:
        log(f"Error restarting {process_config['name']}: {e}", "ERROR")
        append_health_log(f"[FAIL] Error restarting {process_config['name']}: {e}", "ERROR")
        return {
            "success": False,
            "name": process_config["name"],
            "error": str(e)
        }


def get_system_status() -> Dict[str, Any]:
    """Get overall system status."""
    status = {
        "timestamp": datetime.now().isoformat(),
        "orchestrator": "DOWN",
        "orchestrator_pids": [],
        "gmail_watcher": "DOWN",
        "gmail_watcher_pids": [],
        "file_watcher": "DOWN",
        "file_watcher_pids": [],
        "ralph_wiggum": "DOWN",
        "ralph_wiggum_pids": [],
        "scheduler": "DOWN",
        "scheduler_pids": [],
        "overall": "DOWN"
    }

    all_up = True

    for process_config in PROCESSES:
        if process_config["name"] == "Orchestrator":
            result = check_process(process_config)
        elif process_config["name"] == "Gmail Watcher":
            result = check_process(process_config)
        elif process_config["name"] == "File Watcher":
            result = check_process(process_config)
        elif process_config["name"] == "Ralph Wiggum Loop":
            result = check_process(process_config)
        elif process_config["name"] == "Scheduler Integration":
            result = check_process(process_config)
        else:
            result = {"running": False, "pids": []}

        status_key = process_config["name"].lower().replace(" ", "_")
        status[status_key] = "UP" if result["running"] else "DOWN"
        status[f"{status_key}_pids"] = result.get("pids", [])

        if not result["running"] and process_config["critical"]:
            all_up = False

    status["overall"] = "UP" if all_up else "DOWN"

    return status


def run_health_check(auto_restart: bool = True) -> Dict[str, Any]:
    """
    Run comprehensive health check.

    Args:
        auto_restart: If True, automatically restart stopped processes
    """
    log("=" * 50)
    log("HEALTH CHECK STARTED")

    status = get_system_status()

    log(f"Overall Status: {status['overall']}")
    append_health_log(f"## Health Check - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", "INFO")
    append_health_log(f"**Overall Status:** {status['overall']}", "INFO")

    # Check each process
    for process_config in PROCESSES:
        process_name = process_config["name"]
        status_key = process_name.lower().replace(" ", "_")

        is_up = status.get(status_key) == "UP"
        pids = status.get(f"{status_key}_pids", [])

        if is_up:
            log(f"[OK] {process_name}: Running (PIDs: {', '.join(pids) if pids else 'None'})")
            append_health_log(f"[OK] {process_name}: Running (PIDs: {', '.join(pids) if pids else 'None'})", "GOOD")
        else:
            log(f"[DOWN] {process_name}: NOT RUNNING")
            append_health_log(f"[DOWN] {process_name}: Not running", "WARNING")

            # Auto-restart if enabled
            if auto_restart and process_config.get("critical", False):
                log(f"Attempting to restart {process_name}...")
                restart_result = restart_process(process_config)

                if restart_result.get("success"):
                    status[status_key] = "UP"
                    status[f"{status_key}_pids"] = [str(restart_result.get("pid"))]
                else:
                    log(f"Failed to restart {process_name}: {restart_result.get('error')}", "ERROR")

    log("=" * 50)
    log("HEALTH CHECK COMPLETED")

    return status


def run_daemon(check_interval: int = None) -> None:
    """
    Run watchdog in daemon mode, checking every interval.

    Args:
        check_interval: Seconds between checks (default: CHECK_INTERVAL)
    """
    if check_interval is None:
        check_interval = CHECK_INTERVAL

    log(f"Watchdog daemon started (checking every {check_interval // 60} minutes)")
    append_health_log(f"## Watchdog Started - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", "INFO")

    # Initialize health log header
    update_health_header()

    # Create PID file for process management
    pid_file = PROJECT_ROOT / "logs" / "watchdog.pid"
    with open(pid_file, 'w') as f:
        f.write(str(os.getpid()))

    log(f"Watchdog PID: {os.getpid()}")

    # Main loop
    while True:
        try:
            # Run health check with auto-restart
            run_health_check(auto_restart=True)

            # Write regular status update (every 5 minutes)
            log(f"Next check in {check_interval // 60} minutes")

            # Sleep until next check
            time.sleep(check_interval)

        except KeyboardInterrupt:
            log("Watchdog stopped by user")
            append_health_log("## Watchdog Stopped", "INFO")
            break

        except Exception as e:
            log(f"Watchdog error: {e}", "ERROR")
            append_health_log(f"## Error: {e}", "ERROR")
            time.sleep(60)  # Wait 1 minute before retrying


def install_cron(interval_minutes: int = 5) -> bool:
    """
    Install watchdog as a cron job.

    Args:
        interval_minutes: Minutes between health checks (default: 5)

    Returns:
        True if successful, False otherwise
    """
    import tempfile
    import shutil

    log(f"Installing cron job for {interval_minutes}-minute intervals...")

    # Check if crontab is available
    crontab_path = shutil.which("crontab")
    if not crontab_path:
        log("ERROR: crontab not found. Cannot install cron job.", "ERROR")
        log("Install cron: sudo apt-get install cron", "ERROR")
        return False

    # Get current crontab
    try:
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True,
            timeout=10
        )
        current_cron = result.stdout if result.returncode == 0 else ""
    except Exception as e:
        current_cron = ""
        log(f"Could not read existing crontab: {e}", "WARNING")

    # Create new cron entry
    cron_entry = (
        f"*/{interval_minutes} * * * * cd {PROJECT_ROOT} && "
        f"{sys.executable} {PROJECT_ROOT / 'scripts' / 'watchdog.py'} "
        f"--daemon --interval {interval_minutes * 60} "
        f">> {LOG_FILE} 2>&1"
    )

    # Check if watchdog cron already exists
    lines = current_cron.split('\n') if current_cron else []
    new_lines = []
    watchdog_exists = False

    for line in lines:
        if 'watchdog.py' in line and not line.strip().startswith('#'):
            # Replace existing watchdog entry
            new_lines.append(cron_entry)
            watchdog_exists = True
        else:
            new_lines.append(line)

    # Add watchdog entry if it didn't exist
    if not watchdog_exists:
        new_lines.append(cron_entry)

    # Write new crontab
    new_cron = '\n'.join(new_lines) + '\n'

    try:
        # Write to temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.tmp') as f:
            f.write(new_cron)
            temp_file = f.name

        # Install new crontab
        result = subprocess.run(
            ["crontab", temp_file],
            capture_output=True,
            text=True,
            timeout=10
        )

        # Clean up temp file
        Path(temp_file).unlink(missing_ok=True)

        if result.returncode == 0:
            log("✅ Cron job installed successfully!", "INFO")
            log(f"Schedule: Every {interval_minutes} minutes", "INFO")
            log(f"Command: {cron_entry}", "INFO")
            log("\nTo view cron jobs: crontab -l", "INFO")
            log("To remove cron job: crontab -e (delete the watchdog line)", "INFO")
            return True
        else:
            log(f"ERROR: Failed to install cron job: {result.stderr}", "ERROR")
            return False

    except Exception as e:
        log(f"ERROR: Failed to install cron job: {e}", "ERROR")
        return False


def uninstall_cron() -> bool:
    """
    Remove watchdog from cron jobs.

    Returns:
        True if successful, False otherwise
    """
    import tempfile
    import shutil

    log("Removing watchdog cron job...")

    # Check if crontab is available
    crontab_path = shutil.which("crontab")
    if not crontab_path:
        log("ERROR: crontab not found.", "ERROR")
        return False

    # Get current crontab
    try:
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True,
            timeout=10
        )
        current_cron = result.stdout if result.returncode == 0 else ""
    except Exception as e:
        log(f"ERROR: Could not read crontab: {e}", "ERROR")
        return False

    if not current_cron:
        log("No crontab entries found.", "INFO")
        return True

    # Remove watchdog entries
    lines = current_cron.split('\n')
    new_lines = [line for line in lines if 'watchdog.py' not in line]

    if len(new_lines) == len(lines):
        log("No watchdog cron entry found.", "WARNING")
        return True

    # Write new crontab
    new_cron = '\n'.join(new_lines) + '\n'

    try:
        # Write to temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.tmp') as f:
            f.write(new_cron)
            temp_file = f.name

        # Install new crontab
        result = subprocess.run(
            ["crontab", temp_file],
            capture_output=True,
            text=True,
            timeout=10
        )

        # Clean up temp file
        Path(temp_file).unlink(missing_ok=True)

        if result.returncode == 0:
            log("✅ Cron job removed successfully!", "INFO")
            return True
        else:
            log(f"ERROR: Failed to remove cron job: {result.stderr}", "ERROR")
            return False

    except Exception as e:
        log(f"ERROR: Failed to remove cron job: {e}", "ERROR")
        return False


def show_status() -> None:
    """Display current system status."""
    status = get_system_status()

    print("=" * 60)
    print("           AI EMPLOYEE SYSTEM STATUS")
    print("=" * 60)
    print()
    print(f"Overall Status: {status['overall']}")
    print()
    print("-" * 60)
    print(f"{'Component':<20} {'Status':<10} {'PIDs':<20}")
    print("-" * 60)
    print(f"{'Orchestrator':<20} {status['orchestrator']:<10} {', '.join(status['orchestrator_pids']) or 'None':<20}")
    print(f"{'Gmail Watcher':<20} {status['gmail_watcher']:<10} {', '.join(status['gmail_watcher_pids']) or 'None':<20}")
    print(f"{'File Watcher':<20} {status['file_watcher']:<10} {', '.join(status['file_watcher_pids']) or 'None':<20}")
    print(f"{'Ralph Wiggum':<20} {status['ralph_wiggum']:<10} {', '.join(status['ralph_wiggum_pids']) or 'None':<20}")
    print(f"{'Scheduler':<20} {status['scheduler']:<10} {', '.join(status['scheduler_pids']) or 'None':<20}")
    print("-" * 60)
    print()
    print(f"Logs:")
    print(f"  Watchdog:  {LOG_FILE}")
    print(f"  Health:    {HEALTH_LOG_FILE}")
    print()


def check_only_mode() -> int:
    """
    Run a single health check and return exit code.
    Returns 0 if all critical processes are running, 1 otherwise.
    """
    status = get_system_status()

    # Check if all critical processes are up
    critical_up = (
        status.get("orchestrator") == "UP" and
        status.get("gmail_watcher") == "UP"
    )

    # Show status
    show_status()

    if critical_up:
        log("All critical systems operational")
        return 0
    else:
        log("Some critical systems are down!", "ERROR")
        return 1


# ============================================
# MAIN ENTRY POINT
# ============================================

def main():
    parser = argparse.ArgumentParser(
        description="AI Employee System Health Watchdog",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
EXAMPLES:
  # Run health check and show status
  python watchdog.py --status

  # Run health check with auto-restart
  python watchdog.py

  # Run once without auto-restart
  python watchdog.py --check-only

  # Run continuously as daemon
  python watchdog.py --daemon

  # Run with custom interval (10 minutes)
  python watchdog.py --daemon --interval 600

CRON SETUP:
  # Add to crontab for 5-minute intervals:
  */5 * * * * cd /path/to/AI_Employee && python watchdog.py --daemon >> logs/watchdog.log 2>&1

  # OR use auto-install (recommended):
  python watchdog.py --install-cron
        """
    )

    parser.add_argument("--daemon", action="store_true",
                        help="Run continuously as daemon (checks every 5 minutes)")
    parser.add_argument("--interval", type=int, default=CHECK_INTERVAL,
                        help="Check interval in seconds (default: 300)")
    parser.add_argument("--check-only", action="store_true",
                        help="Run single health check and exit")
    parser.add_argument("--status", action="store_true",
                        help="Show current system status")
    parser.add_argument("--restart", action="store_true",
                        help="Restart all stopped processes and exit")
    parser.add_argument("--install-cron", action="store_true",
                        help="Install watchdog as a cron job (runs every 5 minutes)")
    parser.add_argument("--uninstall-cron", action="store_true",
                        help="Remove watchdog from cron jobs")
    parser.add_argument("--cron-interval", type=int, default=5,
                        help="Cron interval in minutes (default: 5, only with --install-cron)")
    args = parser.parse_args()

    # Ensure directories exist
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    HEALTH_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    if args.install_cron:
        success = install_cron(interval_minutes=args.cron_interval)
        return 0 if success else 1

    if args.uninstall_cron:
        success = uninstall_cron()
        return 0 if success else 1

    if args.status:
        show_status()
        return 0

    elif args.check_only:
        # Run health check once, don't auto-restart
        status = get_system_status()
        log("Health check completed (no auto-restart)")

        # Return appropriate exit code
        if status.get("overall") == "UP":
            return 0
        else:
            return 1

    elif args.restart:
        log("Manual restart mode - restarting all stopped processes...")
        # Run health check with auto-restart
        run_health_check(auto_restart=True)
        return 0

    elif args.daemon:
        run_daemon(check_interval=args.interval)
        return 0

    else:
        # Default: run health check with auto-restart
        run_health_check(auto_restart=True)
        return 0


if __name__ == "__main__":
    sys.exit(main())
