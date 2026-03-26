#!/bin/bash
################################################################################
# AI EMPLOYEE - QUICK SETUP SCRIPT
################################################################################
#
# This script sets up the AI Employee system on Linux/Unix systems.
#
# USAGE:
#   chmod +x setup.sh
#   ./setup.sh
#
# OPTIONS:
#   ./setup.sh --minimal    # Minimal install (no cron, no pm2)
#   ./setup.sh --verbose    # Verbose output
#   ./setup.sh --dry-run    # Show what would be done
#
################################################################################

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_CMD="python3"

################################################################################
# UTILITY FUNCTIONS
################################################################################

print_header() {
    echo ""
    echo "${CYAN}${BOLD}============================================================${NC}"
    echo "  $1"
    echo "${CYAN}${BOLD}============================================================${NC}"
    echo ""
}

print_success() {
    echo "${GREEN}  ✅ $1${NC}"
}

print_error() {
    echo "${RED}  ❌ $1${NC}"
}

print_warning() {
    echo "${YELLOW}  ⚠️  $1${NC}"
}

print_info() {
    echo "${CYAN}  ℹ️  $1${NC}"
}

run_silent() {
    if [ "$VERBOSE" = "1" ]; then
        "$@"
    else
        "$@" > /dev/null 2>&1
    fi
}

################################################################################
# INSTALLATION STEPS
################################################################################

check_python() {
    print_info "Checking Python installation..."

    if ! command -v $PYTHON_CMD &> /dev/null; then
        print_error "Python 3 not found"
        print_info "Install Python: sudo apt-get install python3 python3-pip python3-venv"
        return 1
    fi

    PYTHON_VERSION=$($PYTHON_CMD --version | awk '{print $2}')
    print_success "Python $PYTHON_VERSION found"
    return 0
}

check_pip() {
    print_info "Checking pip installation..."

    if ! $PYTHON_CMD -m pip --version &> /dev/null; then
        print_error "pip not found"
        print_info "Install pip: $PYTHON_CMD -m ensurepip --upgrade"
        return 1
    fi

    PIP_VERSION=$($PYTHON_CMD -m pip --version | awk '{print $2}')
    print_success "pip $PIP_VERSION found"
    return 0
}

create_directories() {
    print_info "Creating directory structure..."

    # Vault directories
    mkdir -p "$PROJECT_ROOT/AI_Employee_Vault"/{Inbox,Needs_Action,Approved,Done,Errors,Accounting,Reports,Briefings,Logs,Personal}
    mkdir -p "$PROJECT_ROOT/AI_Employee_Vault/Pending_Approval"/{email,social}
    mkdir -p "$PROJECT_ROOT/AI_Employee_Vault/In_Progress"/{cloud,local}

    # Log directories
    mkdir -p "$PROJECT_ROOT/logs"

    print_success "Directory structure created"
    return 0
}

create_config_files() {
    print_info "Creating configuration files..."

    # Create .env if not exists
    if [ ! -f "$PROJECT_ROOT/.env" ]; then
        cat > "$PROJECT_ROOT/.env" << 'EOF'
# AI Employee Configuration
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
EOF
        print_info "Created .env file - add your credentials there"
    fi

    # Create profile.json
    cat > "$PROJECT_ROOT/AI_Employee_Vault/Personal/profile.json" << EOF
{
  "name": "AI Employee Owner",
  "title": "CEO",
  "company": "Your Company",
  "timezone": "UTC",
  "created": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
}
EOF

    # Create tone.md
    cat > "$PROJECT_ROOT/AI_Employee_Vault/Personal/tone.md" << 'EOF'
# Communication Tone Guidelines

## Writing Style
- Professional yet approachable
- Clear and concise
- Action-oriented

## Voice Characteristics
- Helpful and knowledgeable
- Respectful of time
- Solution-focused
EOF

    # Create behavior.md
    cat > "$PROJECT_ROOT/AI_Employee_Vault/Personal/behavior.md" << 'EOF'
# AI Employee Behavior Guidelines

## Core Principles
1. **Accuracy First**: Always verify information before sending
2. **Human in Control**: Draft actions require approval
3. **Transparent**: Clearly indicate AI-generated content
EOF

    print_success "Configuration files created"
    return 0
}

install_python_packages() {
    print_info "Installing Python packages..."

    if [ "$DRY_RUN" = "1" ]; then
        print_info "Would install: pip install -r requirements.txt"
        return 0
    fi

    if run_silent $PYTHON_CMD -m pip install -r "$PROJECT_ROOT/requirements.txt"; then
        print_success "Python packages installed"
        return 0
    else
        print_warning "Some packages failed to install (non-critical)"
        return 0
    fi
}

install_playwright_browsers() {
    print_info "Installing Playwright browsers..."

    if [ "$DRY_RUN" = "1" ]; then
        print_info "Would install: playwright install --with-deps"
        return 0
    fi

    if run_silent $PYTHON_CMD -m playwright install --with-deps; then
        print_success "Playwright browsers installed"
        return 0
    else
        print_warning "Playwright browsers not installed (LinkedIn features may not work)"
        return 0
    fi
}

setup_gitignore() {
    print_info "Setting up .gitignore..."

    if [ -f "$PROJECT_ROOT/.gitignore" ]; then
        if grep -q "AI Employee" "$PROJECT_ROOT/.gitignore"; then
            print_info ".gitignore already configured"
            return 0
        fi
    fi

    cat > "$PROJECT_ROOT/.gitignore" << 'EOF'
# AI Employee - Git Ignore Configuration

# Credentials and Secrets
.env
*.token
*.session
*_credentials.json
*_secrets.json

# Logs
*.log
logs/*.log

# Dynamic Task Files
AI_Employee_Vault/Inbox/
AI_Employee_Vault/Needs_Action/
AI_Employee_Vault/Pending_Approval/
AI_Employee_Vault/Approved/
AI_Employee_Vault/In_Progress/
AI_Employee_Vault/Done/
AI_Employee_Vault/Errors/

# Python
__pycache__/
*.py[cod]
venv/
env/

# PM2
.pm2/
*.pid
*.seed

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
EOF

    print_success ".gitignore created"
    return 0
}

install_cron() {
    if [ "$NO_CRON" = "1" ]; then
        print_info "Skipping cron installation (--no-cron)"
        return 0
    fi

    print_info "Installing cron jobs..."

    if ! command -v crontab &> /dev/null; then
        print_warning "crontab not found - skipping"
        print_info "Install cron: sudo apt-get install cron"
        return 0
    fi

    if [ "$DRY_RUN" = "1" ]; then
        print_info "Would install cron jobs via install_cron.py"
        return 0
    fi

    # Run Python cron installer
    if [ -f "$PROJECT_ROOT/scripts/install_cron.py" ]; then
        if run_silent $PYTHON_CMD "$PROJECT_ROOT/scripts/install_cron.py"; then
            print_success "Cron jobs installed"
            return 0
        fi
    fi

    print_warning "Cron installation skipped"
    return 0
}

setup_pm2() {
    if [ "$NO_PM2" = "1" ]; then
        print_info "Skipping PM2 setup (--no-pm2)"
        return 0
    fi

    print_info "Setting up PM2..."

    if ! command -v pm2 &> /dev/null; then
        print_warning "PM2 not found - skipping"
        print_info "Install PM2: npm install -g pm2"
        return 0
    fi

    if [ "$DRY_RUN" = "1" ]; then
        print_info "Would set up PM2 ecosystem"
        return 0
    fi

    # Check for ecosystem.config.js
    if [ -f "$PROJECT_ROOT/ecosystem.config.js" ]; then
        if run_silent pm2 start "$PROJECT_ROOT/ecosystem.config.js"; then
            run_silent pm2 save
            print_success "PM2 processes started"
            print_info "View status: pm2 status"
            return 0
        fi
    fi

    print_warning "PM2 setup incomplete"
    return 0
}

print_summary() {
    print_header "INSTALLATION COMPLETE!"

    echo ""
    echo "Next steps:"
    echo "  1. Add credentials to .env file"
    echo "  2. View system status: $PYTHON_CMD scripts/watchdog.py --status"
    echo "  3. Start AI Employee: $PYTHON_CMD scripts/run_ai_employee.py --daemon"
    echo "  4. View logs: tail -f logs/watchdog.log"
    echo ""
}

################################################################################
# MAIN
################################################################################

# Parse arguments
VERBOSE=0
DRY_RUN=0
NO_CRON=0
NO_PM2=0

for arg in "$@"; do
    case $arg in
        --verbose|-v)
            VERBOSE=1
            ;;
        --dry-run)
            DRY_RUN=1
            ;;
        --no-cron)
            NO_CRON=1
            ;;
        --no-pm2)
            NO_PM2=1
            ;;
        --minimal)
            NO_CRON=1
            NO_PM2=1
            ;;
        *)
            # Unknown argument
            ;;
    esac
done

# Start installation
print_header "AI EMPLOYEE - SETUP SCRIPT"
echo "Project Root: $PROJECT_ROOT"
echo "Timestamp: $(date -u +"%Y-%m-%d %H:%M:%S UTC")"
echo ""

# Run installation steps
ERRORS=0

check_python || ERRORS=$((ERRORS + 1))
check_pip || ERRORS=$((ERRORS + 1))
create_directories || ERRORS=$((ERRORS + 1))
create_config_files || ERRORS=$((ERRORS + 1))
setup_gitignore || ERRORS=$((ERRORS + 1))
install_python_packages || ERRORS=$((ERRORS + 1))
install_playwright_browsers || ERRORS=$((ERRORS + 1))

# Optional steps
install_cron
setup_pm2

# Done
if [ $ERRORS -eq 0 ]; then
    print_summary
    exit 0
else
    print_error "Installation completed with $ERRORS error(s)"
    exit 1
fi
