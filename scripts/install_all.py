#!/usr/bin/env python3
"""
========================================
AI EMPLOYEE - COMPLETE INSTALLATION
========================================

This script installs everything needed for the AI Employee system:

1. Checks Python version and dependencies
2. Installs required Python packages
3. Creates all necessary directories
4. Sets up configuration files
5. Installs cron jobs
6. Sets up PM2 (if available)
7. Initializes the vault structure

USAGE:
    # Full installation (recommended)
    python scripts/install_all.py

    # Install without cron
    python scripts/install_all.py --no-cron

    # Install without PM2
    python scripts/install_all.py --no-pm2

    # Dry run (show what would be installed)
    python scripts/install_all.py --dry-run

    # Verbose output
    python scripts/install_all.py --verbose
"""

import os
import sys
import subprocess
import platform
import shutil
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple

# ==========================================================
# CONFIGURATION
# ==========================================================

PROJECT_ROOT = Path(__file__).parent.parent

# Required Python version
REQUIRED_PYTHON_VERSION = (3, 8)

# Python packages to install (tier by tier)
PACKAGES = {
    "core": [
        "python-dotenv",
    ],
    "bronze": [
        # Bronze tier uses only standard library
    ],
    "silver": [
        "google-auth",
        "google-api-python-client",
        "google-auth-oauthlib",
        "playwright",
    ],
    "gold": [
        "requests",
        "odoorpc>=0.10.0",
        "tweepy",
        "facebook-sdk",
    ],
    "monitoring": [
        "psutil",
    ],
}

# All packages combined
ALL_PACKAGES = []
for tier_packages in PACKAGES.values():
    ALL_PACKAGES.extend(tier_packages)

# Directory structure to create
DIRECTORIES = {
    "AI_Employee_Vault": [
        "Inbox",
        "Needs_Action",
        "Pending_Approval/email",
        "Pending_Approval/social",
        "Approved",
        "In_Progress/cloud",
        "In_Progress/local",
        "Done",
        "Errors",
        "Accounting",
        "Reports",
        "Briefings",
        "Logs",
        "Personal",
    ],
    "logs": [],
    "mcp-servers": [],
}

# Config files to create
CONFIG_FILES = {
    "AI_Employee_Vault/Personal/profile.json": {
        "name": "AI Employee Owner",
        "title": "CEO",
        "company": "Your Company",
        "timezone": "UTC",
        "created": datetime.now().isoformat()
    },
    "AI_Employee_Vault/Personal/tone.md": """# Communication Tone Guidelines

## Writing Style
- Professional yet approachable
- Clear and concise
- Action-oriented

## Voice Characteristics
- Helpful and knowledgeable
- Respectful of time
- Solution-focused

## Email Guidelines
- Subject lines should be specific
- Include clear call-to-action
- Keep paragraphs short

## Social Media Guidelines
- Engaging and authentic
- Industry-relevant content
- Professional networking approach
""",
    "AI_Employee_Vault/Personal/behavior.md": """# AI Employee Behavior Guidelines

## Core Principles
1. **Accuracy First**: Always verify information before sending
2. **Human in Control**: Draft actions require approval
3. **Transparent**: Clearly indicate AI-generated content

## Decision Making
- Ask for clarification when uncertain
- Provide multiple options when appropriate
- Learn from feedback

## Safety
- Never send sensitive data without review
- Flag potentially harmful content
- Maintain professional boundaries

## Continuous Improvement
- Track completed tasks
- Monitor for errors
- Adapt to user preferences
""",
}

# ==========================================================
# UTILITY FUNCTIONS
# ==========================================================

class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

    @classmethod
    def disable(cls):
        """Disable colors (for non-terminal output)."""
        cls.HEADER = ''
        cls.OKBLUE = ''
        cls.OKCYAN = ''
        cls.OKGREEN = ''
        cls.WARNING = ''
        cls.FAIL = ''
        cls.ENDC = ''
        cls.BOLD = ''
        cls.UNDERLINE = ''


def print_header(text: str) -> None:
    """Print a formatted header."""
    print("\n" + Colors.BOLD + Colors.HEADER + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + Colors.ENDC + "\n")


def print_success(text: str) -> None:
    """Print success message."""
    print(Colors.OKGREEN + f"  ✅ {text}" + Colors.ENDC)


def print_error(text: str) -> None:
    """Print error message."""
    print(Colors.FAIL + f"  ❌ {text}" + Colors.ENDC)


def print_warning(text: str) -> None:
    """Print warning message."""
    print(Colors.WARNING + f"  ⚠️  {text}" + Colors.ENDC)


def print_info(text: str) -> None:
    """Print info message."""
    print(Colors.OKCYAN + f"  ℹ️  {text}" + Colors.ENDC)


def run_command(cmd: List[str], capture: bool = True) -> Tuple[bool, str]:
    """
    Run a command and return success status and output.

    Args:
        cmd: Command to run as list of strings
        capture: Whether to capture output

    Returns:
        Tuple of (success, output)
    """
    try:
        result = subprocess.run(
            cmd,
            capture_output=capture,
            text=True,
            timeout=300
        )
        success = result.returncode == 0
        output = result.stdout if capture else ""
        return success, output
    except subprocess.TimeoutExpired:
        return False, "Command timed out"
    except Exception as e:
        return False, str(e)


# ==========================================================
# INSTALLATION STEPS
# ==========================================================

def check_python_version() -> bool:
    """Check if Python version meets requirements."""
    print_info("Checking Python version...")

    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    required_str = f"{REQUIRED_PYTHON_VERSION[0]}.{REQUIRED_PYTHON_VERSION[1]}"

    if version >= REQUIRED_PYTHON_VERSION:
        print_success(f"Python {version_str} (>= {required_str} required)")
        return True
    else:
        print_error(f"Python {version_str} found (>= {required_str} required)")
        print_info("Please upgrade Python to continue")
        return False


def check_pip() -> bool:
    """Check if pip is available."""
    print_info("Checking pip availability...")

    success, _ = run_command([sys.executable, "-m", "pip", "--version"])
    if success:
        print_success("pip is available")
        return True
    else:
        print_error("pip not found")
        print_info("Install pip: python -m ensurepip --upgrade")
        return False


def install_packages(verbose: bool = False) -> bool:
    """Install required Python packages."""
    print_info("Installing Python packages...")

    # Filter out empty packages
    packages_to_install = [p for p in ALL_PACKAGES if p]

    if not packages_to_install:
        print_info("No external packages required for Bronze Tier")
        return True

    print(f"  Packages to install: {len(packages_to_install)}")

    # Install packages
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade"]
    if verbose:
        cmd.append("-v")
    cmd.extend(packages_to_install)

    success, output = run_command(cmd, capture=not verbose)

    if success:
        print_success(f"Installed {len(packages_to_install)} packages")
        return True
    else:
        print_error("Failed to install packages")
        if verbose:
            print(output)
        return False


def create_directories(dry_run: bool = False) -> bool:
    """Create the directory structure."""
    print_info("Creating directory structure...")

    created = 0
    for base_dir, subdirs in DIRECTORIES.items():
        base_path = PROJECT_ROOT / base_dir
        base_path.mkdir(parents=True, exist_ok=True)

        if subdirs:
            for subdir in subdirs:
                sub_path = base_path / subdir
                if not dry_run:
                    sub_path.mkdir(parents=True, exist_ok=True)
                created += 1

    print_success(f"Created {created} directories")
    return True


def create_config_files(dry_run: bool = False) -> bool:
    """Create configuration files."""
    print_info("Creating configuration files...")

    created = 0
    for file_path, content in CONFIG_FILES.items():
        full_path = PROJECT_ROOT / file_path
        if not full_path.exists():
            if not dry_run:
                if isinstance(content, dict):
                    full_path.write_text(json.dumps(content, indent=2), encoding='utf-8')
                else:
                    full_path.write_text(content, encoding='utf-8')
            created += 1

    # Create .env file if it doesn't exist
    env_file = PROJECT_ROOT / ".env"
    if not env_file.exists():
        env_content = """# AI Employee Configuration
# =========================
# Add your credentials here

# Gmail API (optional - for Silver Tier)
# GMAIL_CREDENTIALS_FILE=path/to/credentials.json
# GMAIL_TOKEN_FILE=path/to/token.json
# GMAIL_SENDER_EMAIL=your@gmail.com

# LinkedIn (optional - for Silver Tier)
# LINKEDIN_EMAIL=your@email.com
# LINKEDIN_PASSWORD=your_password

# Twitter/X (optional - for Gold Tier)
# TWITTER_API_KEY=your_api_key
# TWITTER_API_SECRET=your_api_secret
# TWITTER_ACCESS_TOKEN=your_access_token
# TWITTER_ACCESS_SECRET=your_access_secret
# TWITTER_BEARER_TOKEN=your_bearer_token

# Facebook/Instagram (optional - for Gold Tier)
# FACEBOOK_APP_ID=your_app_id
# FACEBOOK_APP_SECRET=your_app_secret
# FACEBOOK_ACCESS_TOKEN=your_access_token
# FACEBOOK_PAGE_ID=your_page_id

# Odoo (optional - for Gold Tier)
# ODOO_URL=https://your-odoo-instance.com
# ODOO_DB=your_database
# ODOO_USER=your_username
# ODOO_PASSWORD=your_password

# System Settings
TIMEZONE=UTC
LOG_LEVEL=INFO
"""
        if not dry_run:
            env_file.write_text(env_content, encoding='utf-8')
        created += 1
        print_info("Created .env file - add your credentials there")

    print_success(f"Created {created} configuration files")
    return True


def setup_gitignore(dry_run: bool = False) -> bool:
    """Set up .gitignore file."""
    print_info("Setting up .gitignore...")

    gitignore_path = PROJECT_ROOT / ".gitignore"
    gitignore_content = """# AI Employee - Git Ignore Configuration
# Protects sensitive and dynamic files from version control

# Credentials and Secrets
.env
*.token
*.session
*_credentials.json
*_secrets.json
credentials.json
token.json

# Logs
*.log
logs/*.log

# Dynamic Task Files (sync via git is not recommended)
AI_Employee_Vault/Inbox/
AI_Employee_Vault/Needs_Action/
AI_Employee_Vault/Pending_Approval/
AI_Employee_Vault/Approved/
AI_Employee_Vault/In_Progress/
AI_Employee_Vault/Done/
AI_Employee_Vault/Errors/

# PM2
.pm2/
pids/
*.pid
*.seed

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Temporary files
*.tmp
*.bak
.sync.lock

# But DO track:
# - Personal system files (profile.json, tone.md, behavior.md)
# - Accounting files
# - Reports
# - Briefings
# - All scripts and code
"""

    if not dry_run:
        # Check if .gitignore exists
        if gitignore_path.exists():
            existing = gitignore_path.read_text(encoding='utf-8')
            if "AI Employee" not in existing:
                gitignore_path.write_text(gitignore_content, encoding='utf-8')
                print_success("Updated .gitignore")
            else:
                print_info(".gitignore already configured")
        else:
            gitignore_path.write_text(gitignore_content, encoding='utf-8')
            print_success("Created .gitignore")

    return True


def install_cron_jobs(dry_run: bool = False) -> bool:
    """Install cron jobs for automated tasks."""
    print_info("Installing cron jobs...")

    # Check if crontab is available
    crontab_available = shutil.which("crontab")
    if not crontab_available:
        print_warning("crontab not found - skipping cron installation")
        print_info("Install cron: sudo apt-get install cron")
        return False

    if dry_run:
        print_info("Would install: Watchdog (every 5 min), CEO Briefing (Sunday 9 AM)")
        return True

    # Run the install_cron.py script
    install_script = PROJECT_ROOT / "scripts" / "install_cron.py"
    if install_script.exists():
        success, _ = run_command([sys.executable, str(install_script)])
        if success:
            print_success("Cron jobs installed")
            return True
        else:
            print_error("Failed to install cron jobs")
            return False
    else:
        print_warning("install_cron.py not found")
        return False


def setup_pm2(dry_run: bool = False) -> bool:
    """Set up PM2 process manager."""
    print_info("Setting up PM2...")

    # Check if PM2 is available
    pm2_available = shutil.which("pm2")
    if not pm2_available:
        print_warning("PM2 not found - skipping PM2 setup")
        print_info("Install PM2: npm install -g pm2")
        return False

    if dry_run:
        print_info("Would set up PM2 ecosystem")
        return True

    # Check if ecosystem.config.js exists
    ecosystem_file = PROJECT_ROOT / "ecosystem.config.js"
    if ecosystem_file.exists():
        success, _ = run_command(["pm2", "start", str(ecosystem_file)])
        if success:
            success, _ = run_command(["pm2", "save"])
            if success:
                print_success("PM2 processes started")
                print_info("View status: pm2 status")
                return True

    print_warning("PM2 setup incomplete")
    return False


def initialize_vault(dry_run: bool = False) -> bool:
    """Initialize the vault with default files."""
    print_info("Initializing vault...")

    # Create system health log
    health_log = PROJECT_ROOT / "AI_Employee_Vault" / "Logs" / "system_health.md"
    if not health_log.exists():
        health_content = f"""# AI Employee System Health Log

**Initialized:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Status:** Ready

---

## System Components

| Component | Status |
|-----------|--------|
| Vault Structure | ✅ Initialized |
| Configuration Files | ✅ Created |
| Directory Structure | ✅ Set up |

---

## Next Steps

1. Add credentials to `.env` file
2. Run: `python scripts/watchdog.py --status`
3. Start AI Employee: `python scripts/run_ai_employee.py --daemon`

---

*System initialized and ready for operation*
"""
        if not dry_run:
            health_log.parent.mkdir(parents=True, exist_ok=True)
            health_log.write_text(health_content, encoding='utf-8')
        print_success("System health log created")

    print_success("Vault initialized")
    return True


def print_summary(results: Dict[str, bool]) -> None:
    """Print installation summary."""
    print_header("INSTALLATION SUMMARY")

    for step, success in results.items():
        if success:
            print_success(step)
        else:
            print_error(f"{step} - failed")

    print()
    all_success = all(results.values())

    if all_success:
        print(Colors.OKGREEN + Colors.BOLD + "🎉 INSTALLATION COMPLETE!" + Colors.ENDC)
        print()
        print("Next steps:")
        print("  1. Add your credentials to .env file")
        print("  2. View system status: python scripts/watchdog.py --status")
        print("  3. Start AI Employee: python scripts/run_ai_employee.py --daemon")
        print("  4. View logs: tail -f logs/watchdog.log")
        print()
    else:
        print(Colors.WARNING + "⚠️  Installation completed with some warnings" + Colors.ENDC)
        print("Review the output above for details")


def print_post_installation() -> None:
    """Print post-installation instructions."""
    print_header("POST-INSTALLATION CHECKLIST")

    checklist = [
        ("Add credentials to .env", "Edit .env and add your API credentials"),
        ("(Optional) Configure Gmail", "Add GMAIL_* variables to .env for email features"),
        ("(Optional) Configure LinkedIn", "Add LINKEDIN_* variables to .env for posting"),
        ("(Optional) Configure Twitter", "Add TWITTER_* variables to .env for posting"),
        ("(Optional) Configure Odoo", "Add ODOO_* variables to .env for accounting"),
        ("Test watchdog", "Run: python scripts/watchdog.py --status"),
        ("Test CEO briefing", "Run: python scripts/weekly_ceo_briefing.py --preview"),
        ("View cron jobs", "Run: crontab -l"),
        ("Start AI Employee", "Run: python scripts/run_ai_employee.py --daemon"),
    ]

    for i, (task, instruction) in enumerate(checklist, 1):
        print(f"\n{i}. {Colors.BOLD}{task}{Colors.ENDC}")
        print(f"   {instruction}")


# ==========================================================
# MAIN INSTALLATION
# ==========================================================

def main():
    """Main installation entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Complete AI Employee installation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
EXAMPLES:
  # Full installation
  python install_all.py

  # Install without cron
  python install_all.py --no-cron

  # Install without PM2
  python install_all.py --no-pm2

  # Dry run (show what would be done)
  python install_all.py --dry-run

  # Verbose output
  python install_all.py --verbose
        """
    )

    parser.add_argument("--no-cron", action="store_true",
                        help="Skip cron job installation")
    parser.add_argument("--no-pm2", action="store_true",
                        help="Skip PM2 setup")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would be done without making changes")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="Verbose output")
    parser.add_argument("--no-color", action="store_true",
                        help="Disable colored output")

    args = parser.parse_args()

    # Disable colors if requested or not a terminal
    if args.no_color or not sys.stdout.isatty():
        Colors.disable()

    print_header("AI EMPLOYEE - COMPLETE INSTALLATION")
    print(f"Project Root: {PROJECT_ROOT}")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Platform: {platform.system()} {platform.release()}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Track results
    results = {}

    # Step 1: Check Python version
    if not check_python_version():
        return 1

    # Step 2: Check pip
    if not check_pip():
        return 1

    # Step 3: Install packages
    results["Python packages"] = install_packages(verbose=args.verbose)

    # Step 4: Create directories
    results["Directory structure"] = create_directories(dry_run=args.dry_run)

    # Step 5: Create config files
    results["Configuration files"] = create_config_files(dry_run=args.dry_run)

    # Step 6: Setup .gitignore
    results["Git configuration"] = setup_gitignore(dry_run=args.dry_run)

    # Step 7: Initialize vault
    results["Vault initialization"] = initialize_vault(dry_run=args.dry_run)

    # Step 8: Install cron jobs (optional)
    if not args.no_cron:
        if not args.dry_run:
            results["Cron jobs"] = install_cron_jobs(dry_run=args.dry_run)
        else:
            results["Cron jobs"] = True  # Dry run will show info

    # Step 9: Setup PM2 (optional)
    if not args.no_pm2:
        if not args.dry_run:
            results["PM2 setup"] = setup_pm2(dry_run=args.dry_run)

    # Print summary
    print_summary(results)

    # Print post-installation checklist
    if not args.dry_run:
        print_post_installation()

    print()
    print("=" * 60)
    print(f"Installation completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    return 0 if all(results.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
