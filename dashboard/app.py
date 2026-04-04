#!/usr/bin/env python3
"""
Personal AI Employee Dashboard
================================
A web-based monitoring and control interface for the AI Employee system.
Runs on http://localhost:5000
"""

import os
import sys
import json
import subprocess
import psutil
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, jsonify, request, redirect, url_for, session
from functools import lru_cache
from functools import wraps

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load environment
ENV_FILE = Path(__file__).parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False
app.secret_key = os.environ.get('SECRET_KEY', 'ai-employee-secret-key-2026')

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent
INBOX_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Inbox"
NEEDS_ACTION_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Needs_Action"
DONE_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Done"
BRIEFINGS_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Briefings"
ACCOUNTING_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Accounting"
ERRORS_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Errors"
LOG_PATH = PROJECT_ROOT / "logs" / "ai_employee.log"
PROCESSED_DB = PROJECT_ROOT / "logs" / "processed_tasks.json"
BUSINESS_GOALS_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Business_Goals.md"

# Dashboard credentials
DASHBOARD_USER = os.environ.get("DASHBOARD_USER", "admin")
DASHBOARD_PASSWORD = os.environ.get("DASHBOARD_PASSWORD", "admin123")
DRY_RUN = os.environ.get("DRY_RUN", "false").lower() == "false"
# =======================================


def login_required(f):
    """Decorator to require login for protected routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def parse_markdown_frontmatter(content):
    """Parse frontmatter from markdown files."""
    lines = content.split('\n')
    frontmatter = {}
    content_start = 0

    if lines and lines[0].strip() == '---':
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == '---':
                content_start = i + 1
                break
            if ':' in line:
                key, value = line.split(':', 1)
                frontmatter[key.strip()] = value.strip()

    return frontmatter, '\n'.join(lines[content_start:])


def get_file_info(file_path):
    """Get information about a markdown file."""
    try:
        stat = file_path.stat()
        content = file_path.read_text(encoding='utf-8')
        frontmatter, body = parse_markdown_frontmatter(content)

        # Get title from first heading or use filename
        title = file_path.stem
        for line in body.split('\n')[:10]:
            if line.strip().startswith('#'):
                title = line.strip().lstrip('#').strip()
                break

        return {
            'name': file_path.name,
            'title': title,
            'size': stat.st_size,
            'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M'),
            'created': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M'),
            'frontmatter': frontmatter,
            'preview': body[:200] + '...' if len(body) > 200 else body,
            'status': frontmatter.get('status', 'unknown'),
            'priority': frontmatter.get('priority', 'medium'),
            'type': frontmatter.get('type', 'general')
        }
    except Exception as e:
        return {
            'name': file_path.name,
            'error': str(e)
        }


def get_business_goals():
    """Parse business goals from markdown file."""
    if not BUSINESS_GOALS_PATH.exists():
        return None

    content = BUSINESS_GOALS_PATH.read_text(encoding='utf-8')
    goals = {
        'revenue_target': 10000,
        'current_mtd': 0,
        'ytd_total': 0,
        'metrics': [],
        'projects': []
    }

    # Parse revenue targets
    for line in content.split('\n'):
        if 'Monthly Goal:' in line:
            try:
                goals['revenue_target'] = int(line.split('$')[1].strip().replace(',', ''))
            except (ValueError, IndexError):
                pass
        elif 'Current MTD:' in line:
            try:
                goals['current_mtd'] = int(line.split('$')[1].strip().replace(',', ''))
            except (ValueError, IndexError):
                pass
        elif 'YTD Total:' in line:
            try:
                goals['ytd_total'] = int(line.split('$')[1].strip().replace(',', ''))
            except (ValueError, IndexError):
                pass

    return goals


def get_recent_logs(lines=50):
    """Get recent log entries."""
    if not LOG_PATH.exists():
        return []

    try:
        with open(LOG_PATH, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            recent = all_lines[-lines:]

        logs = []
        for line in recent:
            if '|' in line:
                parts = line.split('|')
                if len(parts) >= 3:
                    logs.append({
                        'timestamp': parts[0].strip(),
                        'level': parts[1].strip(),
                        'message': parts[2].strip()
                    })
            else:
                logs.append({
                    'timestamp': '',
                    'level': 'INFO',
                    'message': line.strip()
                })
        return logs
    except Exception as e:
        return [{'error': str(e)}]


def get_directory_stats(path):
    """Get statistics for a directory."""
    if not path.exists():
        return {'count': 0, 'size': 0}

    files = list(path.glob('*.md'))
    total_size = sum(f.stat().st_size for f in files)

    return {
        'count': len(files),
        'size': total_size
    }


def get_daemon_status():
    """Check status of all system daemons."""
    daemons = [
        {'name': 'orchestrator', 'display': 'Orchestrator', 'script': 'run_ai_employee.py'},
        {'name': 'vault-watcher', 'display': 'Vault Watcher', 'script': 'filesystem_watcher.py'},
        {'name': 'gmail-watcher', 'display': 'Gmail Watcher', 'script': 'watch_gmail.py'},
        {'name': 'system-health', 'display': 'System Health', 'script': 'system_health.py'},
        {'name': 'whatsapp-watcher', 'display': 'WhatsApp Watcher', 'script': 'whatsapp_watcher.py'},
        {'name': 'log-watcher', 'display': 'Log Watcher', 'script': 'log_watcher.py'},
    ]

    status_list = []
    current_user_pid = os.getpid()

    for daemon in daemons:
        found = False
        cpu_percent = 0
        memory_mb = 0

        try:
            # Look for Python processes running the daemon script
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cpu_percent', 'memory_info']):
                try:
                    if proc.info['pid'] == current_user_pid:
                        continue

                    cmdline = proc.info.get('cmdline', [])
                    if cmdline and len(cmdline) > 1:
                        cmdline_str = ' '.join(str(c) for c in cmdline)
                        if daemon['script'] in cmdline_str:
                            found = True
                            # Get CPU and memory usage
                            try:
                                cpu_percent = proc.cpu_percent(interval=0.1)
                                memory_mb = proc.memory_info().rss / 1024 / 1024
                            except (psutil.NoSuchProcess, psutil.AccessDenied):
                                pass
                            break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            pass

        status_list.append({
            'name': daemon['name'],
            'display': daemon['display'],
            'online': found,
            'cpu_percent': round(cpu_percent, 1) if found else 0,
            'memory_mb': round(memory_mb, 1) if found else 0
        })

    return status_list


def get_status():
    """Get overall system status."""
    inbox_files = list(INBOX_PATH.glob('*.md')) if INBOX_PATH.exists() else []
    needs_action_files = list(NEEDS_ACTION_PATH.glob('*.md')) if NEEDS_ACTION_PATH.exists() else []
    done_files = list(DONE_PATH.glob('*.md')) if DONE_PATH.exists() else []
    error_files = list(ERRORS_PATH.glob('*.md')) if ERRORS_PATH.exists() else []

    # Count by priority
    priorities = {'high': 0, 'medium': 0, 'low': 0}
    for f in needs_action_files:
        info = get_file_info(f)
        prio = info.get('priority', 'medium')
        if prio in priorities:
            priorities[prio] += 1

    # Count by status
    status_counts = {}
    for f in needs_action_files:
        info = get_file_info(f)
        status = info.get('status', 'unknown')
        status_counts[status] = status_counts.get(status, 0) + 1

    # Calculate completion percentage
    total_tasks = len(needs_action_files) + len(done_files)
    completed_tasks = len(done_files)
    completion_percent = int((completed_tasks / total_tasks * 100)) if total_tasks > 0 else 0

    # Get recent activity with intent and action items
    recent_activity = []
    for f in sorted(needs_action_files, key=lambda x: x.stat().st_mtime, reverse=True)[:10]:
        info = get_file_info(f)
        recent_activity.append({
            'name': f.name,
            'title': info.get('title', f.stem),
            'intent': extract_intent(f),
            'status': info.get('status', 'pending'),
            'priority': info.get('priority', 'medium'),
            'action': extract_action_item(f),
            'modified': info.get('modified', '')
        })

    return {
        'inbox': len(inbox_files),
        'needs_action': len(needs_action_files),
        'done': len(done_files),
        'errors': len(error_files),
        'priorities': priorities,
        'status_counts': status_counts,
        'daemons': get_daemon_status(),
        'completion_percent': completion_percent,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'recent_activity': recent_activity
    }


def extract_intent(file_path):
    """Extract the intent/purpose from a task file."""
    try:
        content = file_path.read_text(encoding='utf-8')
        for line in content.split('\n')[:20]:
            if line.strip().startswith('## Intent') or line.strip().startswith('## Objective'):
                # Return the next non-empty line
                lines = content.split('\n')
                for i, l in enumerate(lines):
                    if l.strip().startswith('## Intent') or l.strip().startswith('## Objective'):
                        for j in range(i+1, min(i+5, len(lines))):
                            if lines[j].strip() and not lines[j].startswith('#'):
                                return lines[j].strip()[:100]
        return "Process and complete task"
    except:
        return "Unknown"


def extract_action_item(file_path):
    """Extract the next action item from a task file."""
    try:
        content = file_path.read_text(encoding='utf-8')
        in_checklist = False
        for line in content.split('\n'):
            if '## Checklist' in line or '## Next Steps' in line:
                in_checklist = True
                continue
            if in_checklist:
                if line.strip().startswith('- [ ]'):
                    return line.strip().replace('- [ ]', '').strip()
                if line.startswith('##'):
                    break
        return "Review and process"
    except:
        return "Review task"


# ============ ROUTES ============

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username == DASHBOARD_USER and password == DASHBOARD_PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='Invalid credentials')

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout."""
    session.clear()
    return redirect(url_for('login'))


@app.route('/')
@login_required
def index():
    """Main dashboard page."""
    status = get_status()
    logs = get_recent_logs(20)

    return render_template('dashboard.html',
                         status=status,
                         logs=logs,
                         now=datetime.now())


@app.route('/inbox')
@login_required
def inbox():
    """Inbox page."""
    files = []
    if INBOX_PATH.exists():
        for f in sorted(INBOX_PATH.glob('*.md'), key=lambda x: x.stat().st_mtime, reverse=True):
            files.append(get_file_info(f))

    return render_template('inbox.html', files=files, now=datetime.now())


@app.route('/tasks')
@login_required
def tasks():
    """Tasks page."""
    files = []
    if NEEDS_ACTION_PATH.exists():
        for f in sorted(NEEDS_ACTION_PATH.glob('*.md'), key=lambda x: x.stat().st_mtime, reverse=True):
            files.append(get_file_info(f))

    return render_template('tasks.html', files=files, now=datetime.now())


@app.route('/done')
@login_required
def done():
    """Completed tasks page."""
    files = []
    if DONE_PATH.exists():
        for f in sorted(DONE_PATH.glob('*.md'), key=lambda x: x.stat().st_mtime, reverse=True)[:50]:
            files.append(get_file_info(f))

    return render_template('done.html', files=files, now=datetime.now())


@app.route('/logs')
@login_required
def logs():
    """Logs page."""
    log_entries = get_recent_logs(200)

    return render_template('logs.html', logs=log_entries, now=datetime.now())


@app.route('/business')
@login_required
def business():
    """Business goals page."""
    goals = get_business_goals()

    return render_template('business.html', goals=goals, now=datetime.now())


@app.route('/api/status')
def api_status():
    """API endpoint for status."""
    return jsonify(get_status())


@app.route('/api/inbox')
def api_inbox():
    """API endpoint for inbox files."""
    files = []
    if INBOX_PATH.exists():
        for f in sorted(INBOX_PATH.glob('*.md'), key=lambda x: x.stat().st_mtime, reverse=True):
            files.append(get_file_info(f))
    return jsonify(files)


@app.route('/api/tasks')
def api_tasks():
    """API endpoint for tasks."""
    files = []
    if NEEDS_ACTION_PATH.exists():
        for f in sorted(NEEDS_ACTION_PATH.glob('*.md'), key=lambda x: x.stat().st_mtime, reverse=True):
            files.append(get_file_info(f))
    return jsonify(files)


@app.route('/api/file/<path:filepath>')
def api_file(filepath):
    """API endpoint to get file content."""
    # Security: only allow specific paths
    allowed_dirs = ['Inbox', 'Needs_Action', 'Done', 'Errors', 'Briefings', 'Accounting']

    try:
        parts = filepath.split('/')
        if parts[0] not in allowed_dirs:
            return jsonify({'error': 'Access denied'}), 403

        file_path = PROJECT_ROOT / "AI_Employee_Vault" / filepath
        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404

        content = file_path.read_text(encoding='utf-8')
        frontmatter, body = parse_markdown_frontmatter(content)

        return jsonify({
            'path': filepath,
            'frontmatter': frontmatter,
            'content': body,
            'raw': content
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/run', methods=['POST'])
def api_run():
    """Trigger AI Employee to run once."""
    try:
        script = PROJECT_ROOT / "scripts" / "run_ai_employee.py"
        if not script.exists():
            return jsonify({'error': 'Script not found'}), 404

        result = subprocess.run(
            [sys.executable, str(script), '--once'],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(PROJECT_ROOT)
        )

        return jsonify({
            'success': result.returncode == 0,
            'stdout': result.stdout,
            'stderr': result.stderr
        })
    except subprocess.TimeoutExpired:
        return jsonify({'error': 'Script timed out'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("\n" + "=" * 50)
    print("  AI EMPLOYEE DASHBOARD")
    print("=" * 50)
    print(f"Starting server at http://localhost:5000")
    print(f"Project root: {PROJECT_ROOT}")
    print("=" * 50 + "\n")

    app.run(host='0.0.0.0', port=5000, debug=True)
