#!/bin/bash
# ============================================
# AI Employee - Start Script
# ============================================
# This script starts all AI Employee processes
# Usage: ./start.sh [--stop|--restart|--status]

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_DIR="/home/ubuntu/AI_Employee"
PYTHON_CMD="$PROJECT_DIR/venv/bin/python"
PIP_CMD="$PROJECT_DIR/venv/bin/pip"
PM2_CMD="$HOME/.local/bin/pm2"

# ============================================
# Helper Functions
# ============================================

print_header() {
    echo -e "${BLUE}============================================${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}============================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

# ============================================
# Check Functions
# ============================================

check_python() {
    print_info "Checking Python installation..."
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version)
        print_success "Python found: $PYTHON_VERSION"
        return 0
    else
        print_error "Python 3 not found. Installing..."
        sudo apt-get update
        sudo apt-get install -y python3 python3-pip python3-venv
        print_success "Python 3 installed"
        return 0
    fi
}

check_venv() {
    print_info "Checking virtual environment..."
    if [ -d "$PROJECT_DIR/venv" ]; then
        print_success "Virtual environment exists"
        return 0
    else
        print_warning "Virtual environment not found. Creating..."
        cd "$PROJECT_DIR"
        python3 -m venv venv
        print_success "Virtual environment created"
        return 0
    fi
}

check_dependencies() {
    print_info "Checking dependencies..."
    if [ -f "$PROJECT_DIR/requirements.txt" ]; then
        print_info "Installing/upgrading Python packages..."
        "$PIP_CMD" install --upgrade pip -q
        "$PIP_CMD" install -r "$PROJECT_DIR/requirements.txt -q
        print_success "Dependencies installed"
    else
        print_warning "requirements.txt not found, installing core packages..."
        "$PIP_CMD" install --upgrade pip -q
        "$PIP_CMD" install watchdog requests mcp -q
        print_success "Core dependencies installed"
    fi
}

check_pm2() {
    print_info "Checking PM2..."
    if [ -f "$PM2_CMD" ]; then
        PM2_VERSION=$("$PM2_CMD" --version 2>/dev/null || echo "unknown")
        print_success "PM2 found: version $PM2_VERSION"
        return 0
    fi

    print_warning "PM2 not found. Installing..."
    npm install -g pm2
    print_success "PM2 installed"
    PM2_CMD="$HOME/.local/bin/pm2"
    return 0
}

check_env_file() {
    print_info "Checking .env file..."
    if [ -f "$PROJECT_DIR/.env" ]; then
        print_success ".env file exists"
    else
        print_warning ".env file not found. Creating from template..."
        if [ -f "$PROJECT_DIR/.env.example" ]; then
            cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
            print_warning "Please edit .env with your credentials!"
            print_warning "Run: nano $PROJECT_DIR/.env"
        else
            touch "$PROJECT_DIR/.env"
            print_warning "Created empty .env file. Please add your credentials!"
        fi
    fi
}

create_directories() {
    print_info "Creating required directories..."
    mkdir -p "$PROJECT_DIR/AI_Employee_Vault"/{Inbox,Needs_Action,Needs_Approval,Done,Errors,Accounting,Reports,Logs,Accounts,Audit}
    mkdir -p "$PROJECT_DIR/AI_Employee_Vault_Business"/{Inbox,Needs_Action,Done,Errors,Accounting,Reports,Logs}
    mkdir -p "$PROJECT_DIR/AI_Employee_Vault_Personal"/{Inbox,Needs_Action,Done,Errors,Logs}
    mkdir -p "$PROJECT_DIR/logs"
    print_success "Directories created"
}

setup_permissions() {
    print_info "Setting permissions..."
    chmod +x "$PROJECT_DIR/scripts"/*.py 2>/dev/null || true
    chmod +x "$0"  # Make start.sh executable
    chmod +x "$PROJECT_DIR/stop.sh" 2>/dev/null || true
    chmod +x "$PROJECT_DIR/health.sh" 2>/dev/null || true
    print_success "Permissions set"
}

# ============================================
# PM2 Functions
# ============================================

start_pm2() {
    print_header "Starting AI Employee with PM2"

    print_info "Starting all processes..."
    "$PM2_CMD" start "$PROJECT_DIR/ecosystem.config.js"

    print_success "All processes started!"
    echo ""

    print_info "Saving PM2 configuration..."
    "$PM2_CMD" save
    print_success "PM2 configuration saved"

    echo ""
    print_info "Setting up startup script..."
    "$PM2_CMD" startup | tail -n 1
    print_success "Startup script configured!"

    echo ""
    print_header "Process Status"
    sleep 2
    "$PM2_CMD" list
}

stop_pm2() {
    print_header "Stopping AI Employee"
    "$PM2_CMD" stop all
    print_success "All processes stopped"
}

restart_pm2() {
    print_header "Restarting AI Employee"
    "$PM2_CMD" restart all
    print_success "All processes restarted"
}

flush_logs() {
    print_info "Flushing PM2 logs..."
    "$PM2_CMD" flush
    print_success "Logs flushed"
}

# ============================================
# Main Script
# ============================================

show_usage() {
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  start     Start all AI Employee processes (default)"
    echo "  stop      Stop all AI Employee processes"
    echo "  restart   Restart all AI Employee processes"
    echo "  status    Show process status"
    echo "  logs      Show real-time logs"
    echo "  setup     Initial setup (install dependencies)"
    echo "  update    Pull latest changes and restart"
    echo "  health    Run health check"
    echo ""
}

show_status() {
    print_header "AI Employee Status"
    "$PM2_CMD" list
    echo ""
    print_header "Recent Logs (Last 20 lines)"
    "$PM2_CMD" logs --nostream --lines 20
}

show_logs() {
    print_header "AI Employee - Live Logs"
    print_info "Press Ctrl+C to exit log view"
    sleep 2
    "$PM2_CMD" logs
}

run_setup() {
    print_header "AI Employee - Initial Setup"

    check_python
    check_venv
    check_dependencies
    check_pm2
    check_env_file
    create_directories
    setup_permissions

    echo ""
    print_success "Setup complete!"
    echo ""
    print_info "Next steps:"
    echo "  1. Edit .env with your credentials: nano $PROJECT_DIR/.env"
    echo "  2. Start the system: $0 start"
}

run_update() {
    print_header "AI Employee - Update"

    print_info "Stopping all processes..."
    "$PM2_CMD" stop all

    print_info "Pulling latest changes..."
    cd "$PROJECT_DIR"
    git pull origin main

    print_info "Updating dependencies..."
    "$PIP_CMD" install -r requirements.txt -q

    print_info "Restarting all processes..."
    "$PM2_CMD" restart all

    print_success "Update complete!"
}

run_health() {
    print_header "AI Employee - Health Check"

    local all_healthy=true

    # Check PM2 processes
    print_info "Checking PM2 processes..."
    if "$PM2_CMD" list | grep -q "online"; then
        print_success "PM2 processes are running"
        "$PM2_CMD" list | grep "online"
    else
        print_error "No PM2 processes are online!"
        all_healthy=false
    fi

    echo ""

    # Check critical directories
    print_info "Checking directories..."
    for dir in "AI_Employee_Vault" "AI_Employee_Vault_Business" "AI_Employee_Vault_Personal" "logs"; do
        if [ -d "$PROJECT_DIR/$dir" ]; then
            print_success "$dir exists"
        else
            print_error "$dir missing!"
            all_healthy=false
        fi
    done

    echo ""

    # Check .env file
    print_info "Checking .env file..."
    if [ -f "$PROJECT_DIR/.env" ]; then
        print_success ".env file exists"

        # Check for critical variables
        if grep -q "EMAIL_ADDRESS=" "$PROJECT_DIR/.env"; then
            print_success "EMAIL configured"
        else
            print_warning "EMAIL_ADDRESS not set"
        fi

        if grep -q "LINKEDIN_EMAIL=" "$PROJECT_DIR/.env"; then
            print_success "LinkedIn configured"
        else
            print_warning "LinkedIn not configured"
        fi
    else
        print_error ".env file missing!"
        all_healthy=false
    fi

    echo ""

    # Check system resources
    print_info "System resources:"
    echo "  CPU: $(nproc) cores"
    echo "  Memory: $(free -h | awk '/^Mem:/ {print $2 "/" $3 " available"}')"
    echo "  Disk: $(df -h "$PROJECT_DIR" | awk 'NR==2 {print $4 " available"}')"

    echo ""

    if [ "$all_healthy" = true ]; then
        print_success "All health checks passed!"
        return 0
    else
        print_error "Some health checks failed!"
        return 1
    fi
}

# ============================================
# Command Router
# ============================================

cd "$PROJECT_DIR" || {
    print_error "Cannot change to project directory: $PROJECT_DIR"
    exit 1
}

case "${1:-start}" in
    start)
        start_pm2
        ;;
    stop)
        stop_pm2
        ;;
    restart)
        restart_pm2
        ;;
    status)
        show_status
        ;;
    logs)
        show_logs
        ;;
    setup)
        run_setup
        ;;
    update)
        run_update
        ;;
    health)
        run_health
        ;;
    -h|--help|help)
        show_usage
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_usage
        exit 1
        ;;
esac
