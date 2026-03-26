#!/usr/bin/env python3
"""
========================================
UNIFIED CRON INSTALLER FOR AI EMPLOYEE
========================================

This script installs all AI Employee cron jobs at once:
- Watchdog (health monitoring every 5 minutes)
- CEO Briefing (weekly report every Sunday at 9 AM)

USAGE:
    # Install all cron jobs
    python scripts/install_cron.py

    # Install specific jobs
    python scripts/install_cron.py --watchdog-only
    python scripts/install_cron.py --briefing-only

    # Uninstall all cron jobs
    python scripts/install_cron.py --uninstall

    # Show current cron jobs
    python scripts/install_cron.py --status
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent.parent

# Scripts to install
CRON_JOBS = {
    "watchdog": {
        "name": "AI Employee Watchdog",
        "script": "scripts/watchdog.py",
        "schedule": "*/5 * * *",  # Every 5 minutes
        "args": "--daemon",
        "log": "logs/watchdog.log",
        "description": "System health monitoring and auto-restart"
    },
    "ceo_briefing": {
        "name": "CEO Weekly Briefing",
        "script": "scripts/weekly_ceo_briefing.py",
        "schedule": "0 9 * * 0",  # Sunday at 9 AM
        "args": "",
        "log": "logs/ceo_briefing.log",
        "description": "Weekly executive briefing report"
    }
}


def print_header(text: str) -> None:
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def get_current_crontab() -> str:
    """Get current crontab content."""
    try:
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout if result.returncode == 0 else ""
    except Exception:
        return ""


def install_cron_job(job_name: str, job_config: dict) -> bool:
    """Install a single cron job."""
    script_path = PROJECT_ROOT / job_config["script"]

    # Build cron entry
    cron_entry = (
        f"{job_config['schedule']} cd {PROJECT_ROOT} && "
        f"{sys.executable} {script_path}"
    )

    if job_config.get("args"):
        cron_entry += f" {job_config['args']}"

    cron_entry += f" >> {PROJECT_ROOT / job_config['log']} 2>&1"

    # Get current crontab
    current_cron = get_current_crontab()
    lines = current_cron.split('\n') if current_cron else []

    # Check if job already exists
    exists = False
    new_lines = []
    marker = f"# AI_EMPLOYEE_{job_name.upper()}"

    for line in lines:
        if f"{job_config['script']}" in line and not line.strip().startswith('#'):
            # Replace existing entry
            new_lines.append(f"{marker} # {job_config['name']}")
            new_lines.append(cron_entry)
            exists = True
        else:
            new_lines.append(line)

    # Add new entry if it didn't exist
    if not exists:
        new_lines.append(f"{marker} # {job_config['name']}")
        new_lines.append(cron_entry)

    # Write new crontab
    import tempfile
    new_cron = '\n'.join(new_lines) + '\n'

    try:
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.tmp') as f:
            f.write(new_cron)
            temp_file = f.name

        result = subprocess.run(
            ["crontab", temp_file],
            capture_output=True,
            text=True,
            timeout=10
        )

        Path(temp_file).unlink(missing_ok=True)

        if result.returncode == 0:
            print(f"  ✅ Installed: {job_config['name']}")
            print(f"     Schedule: {job_config['schedule']}")
            print(f"     Log: {job_config['log']}")
            return True
        else:
            print(f"  ❌ Failed to install: {job_config['name']}")
            print(f"     Error: {result.stderr}")
            return False

    except Exception as e:
        print(f"  ❌ Error installing {job_name}: {e}")
        return False


def uninstall_cron_jobs() -> bool:
    """Remove all AI Employee cron jobs."""
    current_cron = get_current_crontab()
    if not current_cron:
        print("  ℹ️  No crontab found")
        return True

    lines = current_cron.split('\n')
    new_lines = [
        line for line in lines
        if not any(marker in line for marker in ["# AI_EMPLOYEE_", "watchdog.py", "weekly_ceo_briefing.py"])
    ]

    if len(new_lines) == len(lines):
        print("  ℹ️  No AI Employee cron jobs found")
        return True

    # Write new crontab
    import tempfile
    new_cron = '\n'.join(new_lines) + '\n'

    try:
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.tmp') as f:
            f.write(new_cron)
            temp_file = f.name

        result = subprocess.run(
            ["crontab", temp_file],
            capture_output=True,
            text=True,
            timeout=10
        )

        Path(temp_file).unlink(missing_ok=True)

        if result.returncode == 0:
            print("  ✅ All AI Employee cron jobs removed")
            return True
        else:
            print(f"  ❌ Failed to remove cron jobs: {result.stderr}")
            return False

    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def show_status() -> None:
    """Show current cron job status."""
    current_cron = get_current_crontab()

    if not current_cron:
        print("  ℹ️  No crontab entries found")
        return

    lines = current_cron.split('\n')
    ai_jobs = []

    for line in lines:
        if any(marker in line for marker in ["watchdog.py", "weekly_ceo_briefing.py"]):
            if not line.strip().startswith('#'):
                ai_jobs.append(line)

    if not ai_jobs:
        print("  ℹ️  No AI Employee cron jobs currently installed")
        return

    print("  📋 Currently installed AI Employee cron jobs:")
    for job in ai_jobs:
        # Extract schedule
        parts = job.split('cd ')
        if parts:
            schedule = parts[0].strip()
            print(f"     {schedule}")


def install_all_jobs(include: list = None) -> bool:
    """Install all or selected cron jobs."""
    if include is None:
        include = list(CRON_JOBS.keys())

    print("Installing AI Employee cron jobs...\n")

    all_success = True
    for job_name, job_config in CRON_JOBS.items():
        if job_name in include:
            if not install_cron_job(job_name, job_config):
                all_success = False

    return all_success


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Unified cron installer for AI Employee system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
EXAMPLES:
  # Install all cron jobs
  python install_cron.py

  # Install only watchdog
  python install_cron.py --watchdog-only

  # Install only CEO briefing
  python install_cron.py --briefing-only

  # Uninstall all cron jobs
  python install_cron.py --uninstall

  # Show current status
  python install_cron.py --status

AFTER INSTALL:
  # Verify cron jobs
  crontab -l

  # View logs
  tail -f logs/watchdog.log
  tail -f logs/ceo_briefing.log
        """
    )

    parser.add_argument(
        "--watchdog-only",
        action="store_true",
        help="Install only watchdog cron job"
    )
    parser.add_argument(
        "--briefing-only",
        action="store_true",
        help="Install only CEO briefing cron job"
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Remove all AI Employee cron jobs"
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Show current cron job status"
    )

    args = parser.parse_args()

    print_header("AI EMPLOYEE CRON INSTALLER")

    # Handle status request
    if args.status:
        show_status()
        return 0

    # Handle uninstall
    if args.uninstall:
        print("Uninstalling AI Employee cron jobs...\n")
        success = uninstall_cron_jobs()
        print()
        if success:
            print("✅ Uninstall complete!")
        else:
            print("❌ Some errors occurred during uninstall")
        return 0 if success else 1

    # Determine which jobs to install
    jobs_to_install = list(CRON_JOBS.keys())

    if args.watchdog_only:
        jobs_to_install = ["watchdog"]
    elif args.briefing_only:
        jobs_to_install = ["ceo_briefing"]

    # Check if crontab is available
    crontab_path = subprocess.run(["which", "crontab"], capture_output=True, text=True)
    if not crontab_path.stdout.strip():
        print("❌ ERROR: crontab not found!")
        print("\nTo install cron:")
        print("  sudo apt-get update")
        print("  sudo apt-get install cron")
        print("  sudo systemctl enable cron")
        print("  sudo systemctl start cron")
        return 1

    # Install jobs
    success = install_all_jobs(include=jobs_to_install)

    print()
    if success:
        print("✅ All cron jobs installed successfully!")
        print()
        print("To view cron jobs:")
        print("  crontab -l")
        print()
        print("To view logs:")
        print("  tail -f logs/watchdog.log")
        print("  tail -f logs/ceo_briefing.log")
    else:
        print("⚠️  Some jobs failed to install. Check the output above.")

    print()
    print("=" * 60)

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
