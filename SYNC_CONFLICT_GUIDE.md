# Vault Synchronization - Conflict Resolution Guide

**Beginner-friendly guide to resolve Git conflicts when syncing vault changes**

---

## Understanding Sync Conflicts

Conflicts happen when:
1. Both local and cloud VM made changes to the same file
2. Changes were made in different orders
3. Git cannot automatically merge the changes

---

## 🚨 First: Don't Panic!

Conflicts are normal and solvable. Your data is safe!

---

## Quick Assessment

Check what kind of conflict you have:

```bash
./sync.sh --check
```

This will show:
- Uncommitted changes count
- How many commits behind/ahead
- Current git status

---

## Resolution Methods

### Method 1: STASH & SYNC (Recommended - Safest)

**Use when:** You have local changes you want to keep

```bash
# Stash your local changes
./sync.sh --stash

# This will:
# 1. Save your changes temporarily
# 2. Pull latest from GitHub
# 3. Try to reapply your changes
```

**If stash succeeds:** You're done! ✅

**If stash fails:**
```bash
# Check what's stashed
git stash list

# View stashed changes
git stash show -p

# Apply manually
git stash pop

# Resolve any conflicts (see below)
```

---

### Method 2: DISCARD & SYNC

**Use when:** Your local changes are not important

```bash
# Discard ALL local changes
./sync.sh --discard

# This will:
# 1. Reset to last commit
# 2. Remove all untracked files
# 3. Pull latest from GitHub
```

⚠️ **Warning:** This deletes your local changes permanently!

---

### Method 3: MANUAL RESOLUTION

**Use when:** You need to keep both sets of changes

#### Step 1: Enter Resolution Mode

```bash
./sync.sh --resolve
```

#### Step 2: See What's Conflicted

```bash
git status
```

You'll see files marked as `both modified`

#### Step 3: Open Conflicted File

Look for conflict markers:

```markdown
<<<<<<< HEAD
Your local version
=======
Remote version from GitHub
>>>>>>> origin/main
```

#### Step 4: Edit the File

Choose which version to keep, or merge both:

**Option A - Keep local version:**
```bash
# Keep everything between <<<<<<< HEAD and =======
# Delete everything between ======= and >>>>>>> origin/main
# Remove the conflict markers
```

**Option B - Keep remote version:**
```bash
# Keep everything between ======= and >>>>>>> origin/main
# Delete everything between <<<<<<< HEAD and =======
# Remove the conflict markers
```

**Option C - Keep both:**
```bash
# Manually merge the content you want
# Remove all conflict markers
```

#### Step 5: Mark as Resolved

```bash
git add <resolved-file>
```

#### Step 6: Continue Rebase

```bash
git rebase --continue
```

#### Step 7: Push Changes

```bash
git push origin main
```

---

## Common Scenarios

### Scenario 1: Personal System Files Conflict

**File:** `AI_Employee_Vault/Personal/profile.json`

**Solution:** Keep both, merge manually

1. Open the file
2. Look for `tone` and `behavior` sections
3. Keep the most recent version of each section
4. Save and run: `git add AI_Employee_Vault/Personal/profile.json`

### Scenario 2: Accounting File Conflict

**File:** `AI_Employee_Vault/Accounting/Current_Month.md`

**Solution:** Keep remote (cloud VM has latest entries)

```bash
# Use remote version
git checkout --theirs AI_Employee_Vault/Accounting/Current_Month.md
git add AI_Employee_Vault/Accounting/Current_Month.md
git rebase --continue
```

### Scenario 3: Script/Code Conflict

**File:** `scripts/some_script.py`

**Solution:** Keep remote (code updates from GitHub)

```bash
# Use remote version (latest code)
git checkout --theirs scripts/some_script.py
git add scripts/some_script.py
git rebase --continue
```

---

## Emergency Commands

### Abort Everything (Start Over)

```bash
# Abort rebase
git rebase --abort

# Go back to original state
git reset --hard HEAD

# Now sync fresh
./sync.sh
```

### See What Changed

```bash
# See local changes only
git diff HEAD

# See incoming remote changes
git diff HEAD origin/main

# See both sides
git diff HEAD...origin/main
```

### Specific File Conflict

```bash
# See conflict in one file
git diff --ours HEAD            # Your version
git diff --theirs HEAD          # Remote version
```

---

## Prevention Tips

### 1. Commit Before Syncing

```bash
# Commit your changes first
git add .
git commit -m "My changes"

# Then sync
./sync.sh
```

### 2. Sync Regularly

On local machine, sync before making big changes:
```bash
./sync.sh
```

### 3. Edit Different Files

If cloud VM edits `Accounting/` and you edit `Personal/`, no conflicts!

### 4. Use Branches for Big Changes

```bash
# Create a branch for big changes
git checkout -b feature-branch

# Make your changes
# ...

# Merge when done
git checkout main
git merge feature-branch
```

---

## Quick Reference Commands

| Command | Purpose |
|---------|---------|
| `./sync.sh` | Sync with remote (safe pull) |
| `./sync.sh --stash` | Stash changes, sync, reapply |
| `./sync.sh --discard` | Discard local, sync |
| `./sync.sh --resolve` | Manual conflict resolution |
| `./sync.sh --check` | Check sync status |
| `git status` | See what's changed |
| `git rebase --abort` | Cancel rebase |
| `git rebase --continue` | Continue after resolving |

---

## Still Stuck?

### Full Reset (Last Resort)

⚠️ **This deletes all local changes!**

```bash
# 1. Stop PM2 (if running)
pm2 stop all

# 2. Reset everything
git fetch origin
git reset --hard origin/main
git clean -fd

# 3. Restart PM2
pm2 start all
```

### Get Help

Check logs:
```bash
# View sync log
cat logs/sync.log

# View last 10 entries
tail -n 10 logs/sync.log
```

---

## Summary

- **Stash first** when you have local changes
- **Check status** with `./sync.sh --check`
- **Keep remote** for code and accounting files
- **Merge manually** for personal system files
- **Abort and retry** if you get stuck

---

## Cron Job (Cloud VM Auto-Sync)

The cloud VM runs sync automatically every 2 minutes:

```bash
*/2 * * * * cd /home/ubuntu/AI_Employee && ./sync.sh >> logs/sync.log 2>&1
```

To setup cron:
```bash
crontab -e

# Add this line:
*/2 * * * * cd /home/ubuntu/AI_Employee && ./sync.sh >> logs/sync.log 2>&1
```

To view cron logs:
```bash
tail -f logs/sync.log
```
