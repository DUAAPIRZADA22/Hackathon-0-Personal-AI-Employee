#!/bin/bash
# ============================================
# AI Employee - Health Check Script
# ============================================
# Run this to verify all components are working

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

PROJECT_DIR="/home/ubuntu/AI_Employee"
PM2_CMD="$HOME/.local/bin/pm2"
PYTHON_CMD="$PROJECT_DIR/venv/bin/python"

# Health check summary
HEALTHY=0
WARNINGS=0
ERRORS=0

print_header() {
    echo -e "${BLUE}============================================${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}============================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
    ((HEALTHY++))
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
    ((WARNINGS++))
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
    ((ERRORS++))
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

cd "$PROJECT_DIR" || exit 1

clear
print_header "AI Employee - Health Check"
echo ""

# ============================================
# 1. PM2 Process Health
# ============================================
print_info "1. Checking PM2 Processes..."
echo ""

PROCESS_NAMES=("ai-employee-orchestrator" "gmail-watcher" "file-watcher" "ralph-wiggum-loop" "log-watcher" "scheduler-integration")

for process in "${PROCESS_NAMES[@]}"; do
    if "$PM2_CMD" list | grep -q "$process.*online"; then
        print_success "$process is running"
    else
        print_error "$process is not running!"
    fi
done

echo ""

# ============================================
# 2. Directory Health
# ============================================
print_info "2. Checking Directory Structure..."
echo ""

DIRS=(
    "AI_Employee_Vault/Inbox"
    "AI_Employee_Vault/Needs_Action"
    "AI_Employee_Vault/Done"
    "AI_Employee_Vault/Errors"
    "AI_Employee_Vault/Accounting"
    "AI_Employee_Vault/Reports"
    "AI_Employee_Vault/Personal"
    "AI_Employee_Vault_Business"
    "AI_Employee_Vault_Personal"
    "logs"
)

for dir in "${DIRS[@]}"; do
    if [ -d "$PROJECT_DIR/$dir" ]; then
        print_success "$dir exists"
    else
        print_error "$dir missing!"
    fi
done

echo ""

# ============================================
# 3. Configuration Health
# ============================================
print_info "3. Checking Configuration..."
echo ""

if [ -f "$PROJECT_DIR/.env" ]; then
    print_success ".env file exists"

    # Check critical variables
    if grep -q "EMAIL_ADDRESS=" "$PROJECT_DIR/.env" && ! grep -q "EMAIL_ADDRESS=$" "$PROJECT_DIR/.env"; then
        print_success "EMAIL configured"
    else
        print_warning "EMAIL not configured"
    fi

    if grep -q "LINKEDIN_EMAIL=" "$PROJECT_DIR/.env" && ! grep -q "LINKEDIN_EMAIL=$" "$PROJECT_DIR/.env"; then
        print_success "LinkedIn configured"
    else
        print_warning "LinkedIn not configured"
    fi

    if grep -q "ODOO_URL=" "$PROJECT_DIR/.env"; then
        print_success "Odoo configured"
    else
        print_warning "Odoo not configured"
    fi

    if grep -q "TWITTER_BEARER_TOKEN=" "$PROJECT_DIR/.env" && ! grep -q "TWITTER_BEARER_TOKEN=your_" "$PROJECT_DIR/.env"; then
        print_success "Twitter configured"
    else
        print_warning "Twitter not configured"
    fi
else
    print_error ".env file missing!"
fi

echo ""

# ============================================
# 4. Python Dependencies
# ============================================
print_info "4. Checking Python Dependencies..."
echo ""

CRITICAL_PACKAGES=("watchdog" "requests" "mcp")

for package in "${CRITICAL_PACKAGES[@]}"; do
    if "$PYTHON_CMD" -c "import $package" 2>/dev/null; then
        print_success "$package installed"
    else
        print_error "$package missing!"
    fi
done

echo ""

# ============================================
# 5. Log Files
# ============================================
print_info "5. Checking Logs..."
echo ""

if [ -f "$PROJECT_DIR/logs/ai_employee.log" ]; then
    SIZE=$(du -h "$PROJECT_DIR/logs/ai_employee.log" | cut -f1)
    print_success "Main log exists ($SIZE)"
else
    print_warning "Main log not found (will be created on first run)"
fi

echo ""

# ============================================
# 6. System Resources
# ============================================
print_info "6. System Resources..."
echo ""

CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | cut -d'%' -f1)
MEM_USAGE=$(free | awk '/Mem:/ {printf "%.1f", ($3/$2) * 100}')
DISK_USAGE=$(df "$PROJECT_DIR" | awk 'NR==2 {print $5}')

print_info "CPU: ${CPU_USAGE}% used"
print_info "Memory: ${MEM_USAGE}% used"
print_info "Disk: ${DISK_USAGE} used"

if (( $(echo "$MEM_USAGE > 80" | bc -l) )); then
    print_warning "High memory usage!"
fi

if (( $(echo "$DISK_USAGE > 80" | bc -l) )); then
    print_warning "High disk usage!"
fi

echo ""

# ============================================
# 7. Recent Activity
# ============================================
print_info "7. Recent Activity (Last 10 minutes)..."
echo ""

RECENT_FILES=$(find "$PROJECT_DIR/AI_Employee_Vault/Inbox" -name "*.md" -mmin -10 2>/dev/null | wc -l)
RECENT_DONE=$(find "$PROJECT_DIR/AI_Employee_Vault/Done" -name "*.md" -mmin -10 2>/dev/null | wc -l)

print_info "New inbox items (10min): $RECENT_FILES"
print_info "Completed tasks (10min): $RECENT_DONE"

echo ""

# ============================================
# 8. PM2 Startup on Boot
# ============================================
print_info "8. PM2 Startup Configuration..."
echo ""

if pm2 startup list 2>/dev/null | grep -q "ubuntu"; then
    print_success "PM2 startup configured"
else
    print_warning "PM2 startup not configured. Run: pm2 startup"
fi

echo ""

# ============================================
# SUMMARY
# ============================================
print_header "Health Check Summary"
echo ""

print_info "Healthy:   $GREEN$HEALTHY${NC} checks passed"
print_info "Warnings:  $YELLOW$WARNINGS${NC} warnings"
print_info "Errors:    $RED$ERRORS${NC} errors"

echo ""

if [ $ERRORS -eq 0 ]; then
    print_success "All critical systems operational!"
    echo ""

    print_info "Useful commands:"
    echo "  View status:    $0 status"
    echo "  View logs:      pm2 logs"
    echo "  Restart all:    pm2 restart all"
    echo ""
    exit 0
else
    print_error "Some systems require attention!"
    echo ""
    exit 1
fi
