#!/bin/bash
# ============================================
# AI Employee - Stop Script
# ============================================
# This script stops all AI Employee processes

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

PROJECT_DIR="/home/ubuntu/AI_Employee"
PM2_CMD="$HOME/.local/bin/pm2"

print_header() {
    echo -e "${BLUE}============================================${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}============================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

cd "$PROJECT_DIR" || exit 1

print_header "Stopping AI Employee"

print_info "Stopping all PM2 processes..."
"$PM2_CMD" stop all

print_success "All processes stopped"

print_info "Flushing logs..."
"$PM2_CMD" flush

print_success "AI Employee stopped"
