#!/bin/bash
# ============================================
# AI Employee - Vault Sync Script
# ============================================
# Safely pulls vault changes from GitHub with conflict prevention
# Usage: ./sync.sh [--force|--check|--status]
#
# Cloud VM: Run automatically via cron every 2 minutes
# Local Machine: Run manually to pull latest changes

set -e

# ============================================
# Configuration
# ============================================
PROJECT_DIR="/home/ubuntu/AI_Employee"
LOG_FILE="$PROJECT_DIR/logs/sync.log"
LOCK_FILE="$PROJECT_DIR/.sync.lock"
MAX_LOCK_AGE=300  # 5 minutes - stale lock timeout

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ============================================
# Helper Functions
# ============================================

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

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
# Lock Management
# ============================================

acquire_lock() {
    # Check if lock file exists and is stale
    if [ -f "$LOCK_FILE" ]; then
        LOCK_AGE=$(($(date +%s) - $(stat -c %Y "$LOCK_FILE")))

        if [ $LOCK_AGE -gt $MAX_LOCK_AGE ]; then
            print_warning "Removing stale lock file (${LOCK_AGE}s old)"
            rm -f "$LOCK_FILE"
        else
            print_warning "Sync already in progress (lock age: ${LOCK_AGE}s)"
            print_info "If this is incorrect, run: ./sync.sh --force"
            exit 1
        fi
    fi

    # Create lock file
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $$" > "$LOCK_FILE"
    trap 'release_lock' EXIT
}

release_lock() {
    rm -f "$LOCK_FILE" 2>/dev/null || true
}

# ============================================
# Git Operations
# ============================================

check_git_status() {
    print_info "Checking git status..."

    cd "$PROJECT_DIR" || exit 1

    # Check if we're in a git repo
    if ! git rev-parse --git-dir > /dev/null 2>&1; then
        print_error "Not a git repository!"
        exit 1
    fi

    # Check for uncommitted changes
    if [ -n "$(git status --porcelain)" ]; then
        print_warning "You have uncommitted changes:"
        git status --short
        echo ""
        print_info "Options:"
        echo "  1. Stash changes: ./sync.sh --stash"
        echo "  2. Discard changes: ./sync.sh --discard"
        echo "  3. Force sync: ./sync.sh --force"
        exit 1
    fi

    print_success "Working directory is clean"
}

check_remote() {
    print_info "Checking remote repository..."

    # Check if remote exists
    if ! git remote get-url origin > /dev/null 2>&1; then
        print_error "No remote 'origin' configured!"
        exit 1
    fi

    REMOTE_URL=$(git remote get-url origin)
    print_success "Remote: $REMOTE_URL"

    # Fetch from remote
    print_info "Fetching from remote..."
    git fetch origin -q

    # Check if local branch exists
    CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)
    if [ "$CURRENT_BRANCH" = "HEAD" ]; then
        print_error "No current branch! Creating main branch..."
        git checkout -b main
        CURRENT_BRANCH="main"
    fi

    print_success "Branch: $CURRENT_BRANCH"

    # Check if remote branch exists
    if ! git rev-parse --verify "origin/$CURRENT_BRANCH" > /dev/null 2>&1; then
        print_warning "Remote branch 'origin/$CURRENT_BRANCH' does not exist"
        print_info "Will push initial commit"
        return 1
    fi

    return 0
}

has_local_commits() {
    # Check if local has commits that remote doesn't have
    LOCAL=$(git rev-parse "$CURRENT_BRANCH")
    REMOTE=$(git rev-parse "origin/$CURRENT_BRANCH")

    if [ "$LOCAL" != "$REMOTE" ]; then
        # Check if local is ahead of remote
        if git merge-base --is-ancestor "$REMOTE" "$LOCAL" 2>/dev/null; then
            return 0  # Local has commits not on remote
        else
            return 1  # Local and remote have diverged
        fi
    fi

    return 0  # Same
}

sync_safe_pull() {
    print_header "Safe Vault Sync"
    log "Starting safe sync..."

    acquire_lock

    check_git_status
    check_remote || return 0

    CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)

    # Check if we need to pull
    LOCAL_COMMIT=$(git rev-parse HEAD)
    REMOTE_COMMIT=$(git rev-parse "origin/$CURRENT_BRANCH")

    if [ "$LOCAL_COMMIT" = "$REMOTE_COMMIT" ]; then
        print_success "Already up to date!"
        log "Already up to date"
        return 0
    fi

    print_info "New changes available on remote"

    # Check if local and remote have diverged
    if ! git merge-base --is-ancestor "$LOCAL_COMMIT" "$REMOTE_COMMIT" 2>/dev/null; then
        print_error "Local and remote have diverged!"
        echo ""
        print_info "Local commits:"
        git log --oneline HEAD ^origin/$CURRENT_BRANCH | head -5
        echo ""
        print_info "Remote commits:"
        git log --oneline origin/$CURRENT_BRANCH ^HEAD | head -5
        echo ""
        print_warning "Manual intervention required!"
        print_info "Run: ./sync.sh --resolve"
        log "Sync failed: diverged branches"
        return 1
    fi

    # Safe to pull - use rebase for linear history
    print_info "Pulling changes (rebase)..."

    if git pull --rebase origin "$CURRENT_BRANCH"; then
        print_success "Sync complete!"
        log "Sync successful: pulled from origin/$CURRENT_BRANCH"

        # Show what changed
        NEW_COMMITS=$(git rev-list --count "HEAD@{1}..HEAD" 2>/dev/null || echo "0")
        if [ "$NEW_COMMITS" -gt 0 ]; then
            print_info "New commits: $NEW_COMMITS"
            git log --oneline HEAD@{1}..HEAD | while read line; do
                print_info "  - $line"
            done
        fi

        return 0
    else
        print_error "Pull failed!"
        log "Sync failed: git pull error"
        return 1
    fi
}

sync_force() {
    print_header "Force Sync"
    log "Starting forced sync..."

    acquire_lock

    print_warning "Force mode enabled - will discard local changes!"

    # Reset to remote
    print_info "Fetching from remote..."
    git fetch origin

    CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)

    print_info "Resetting to origin/$CURRENT_BRANCH..."
    git reset --hard "origin/$CURRENT_BRANCH"

    print_success "Force sync complete!"
    log "Force sync successful"
}

sync_stash() {
    print_header "Stash & Sync"
    log "Stashing local changes..."

    acquire_lock

    # Stash local changes
    print_info "Stashing local changes..."
    STASH_NAME="sync-stash-$(date +%Y%m%d_%H%M%S)"

    if git stash push -u -m "$STASH_NAME"; then
        print_success "Changes stashed: $STASH_NAME"

        # Now sync
        if sync_safe_pull; then
            print_info "Attempting to reapply stashed changes..."

            # Try to reapply stash
            if git stash pop; then
                print_success "Stashed changes reapplied!"
                log "Stash reapplied successfully"
            else
                print_warning "Could not reapply stash automatically"
                print_info "Stash saved as: $STASH_NAME"
                print_info "To apply manually: git stash pop"
                log "Stash not reapplied"
            fi
        fi
    else
        print_error "Stash failed!"
        return 1
    fi
}

sync_discard() {
    print_header "Discard & Sync"
    log "Discarding local changes..."

    acquire_lock

    print_warning "This will discard ALL local changes!"

    # Reset local changes
    print_info "Resetting local changes..."
    git reset --hard HEAD

    # Clean untracked files
    print_info "Cleaning untracked files..."
    git clean -fd

    # Now sync
    sync_safe_pull
}

sync_resolve() {
    print_header "Resolve Conflicts"
    echo ""
    print_warning "Manual conflict resolution required!"
    echo ""

    acquire_lock

    # Check current status
    print_info "Current git status:"
    git status

    echo ""
    print_info "Conflict Resolution Steps:"
    echo ""
    echo "1. Review conflicts:"
    echo "   git status"
    echo "   git diff"
    echo ""
    echo "2. Edit conflicted files and resolve conflicts"
    echo ""
    echo "3. Mark conflicts as resolved:"
    echo "   git add <resolved-files>"
    echo ""
    echo "4. Complete the rebase:"
    echo "   git rebase --continue"
    echo ""
    echo "5. If you want to abort:"
    echo "   git rebase --abort"
    echo ""
    echo "6. After resolving, push changes:"
    echo "   git push origin $CURRENT_BRANCH"
    echo ""

    log "Manual conflict resolution initiated"
}

sync_check() {
    print_header "Sync Status Check"

    cd "$PROJECT_DIR" || exit 1

    print_info "Git Status:"
    git status --short
    echo ""

    print_info "Branch Info:"
    echo "  Local:  $(git rev-parse --abbrev-ref HEAD)"
    echo "  Commit: $(git rev-parse --short HEAD)"
    echo "  Remote: $(git remote get-url origin 2>/dev/null || echo 'none')"
    echo ""

    # Check for uncommitted changes
    UNCOMMITTED=$(git status --porcelain | wc -l)
    print_info "Uncommitted changes: $UNCOMMITTED"

    # Check if we're behind/ahead
    CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)
    if git rev-parse --verify "origin/$CURRENT_BRANCH" > /dev/null 2>&1; then
        BEHIND=$(git rev-list --count "HEAD..origin/$CURRENT_BRANCH" 2>/dev/null || echo "0")
        AHEAD=$(git rev-list --count "origin/$CURRENT_BRANCH..HEAD" 2>/dev/null || echo "0")

        print_info "Behind remote: $BEHIND commits"
        print_info "Ahead of remote: $AHEAD commits"
    fi
}

show_recent_activity() {
    print_info "Recent sync activity:"
    echo ""

    if [ -f "$LOG_FILE" ]; then
        tail -n 10 "$LOG_FILE" | while read line; do
            echo "  $line"
        done
    else
        print_info "No sync log found"
    fi
}

# ============================================
# Command Router
# ============================================

cd "$PROJECT_DIR" || exit 1

# Create logs directory if needed
mkdir -p logs

case "${1:-sync}" in
    sync)
        sync_safe_pull
        ;;
    --force|force)
        sync_force
        ;;
    --stash|stash)
        sync_stash
        ;;
    --discard|discard)
        sync_discard
        ;;
    --resolve|resolve)
        sync_resolve
        ;;
    --check|check|status)
        sync_check
        show_recent_activity
        ;;
    --help|help|-h)
        echo "AI Employee - Vault Sync"
        echo ""
        echo "Usage: $0 [COMMAND]"
        echo ""
        echo "Commands:"
        echo "  sync (default)    Safely pull latest changes from GitHub"
        echo "  --force           Force reset to remote (discards local changes)"
        echo "  --stash           Stash local changes, pull, then reapply"
        echo "  --discard         Discard all local changes and pull"
        echo "  --resolve         Enter conflict resolution mode"
        echo "  --check           Show sync status"
        echo ""
        echo "Examples:"
        echo "  $0                # Sync with remote"
        echo "  $0 --stash        # Stash changes before sync"
        echo "  $0 --check        # Check sync status"
        echo ""
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        echo "Run: $0 --help"
        exit 1
        ;;
esac
