#!/usr/bin/env python3
"""
Gmail IMAP Watcher - Monitors Gmail inbox and converts emails to AI Employee tasks.

This script connects to Gmail via IMAP, monitors for new emails,
and creates task files in the AI_Employee_Vault/Inbox folder.

Usage:
    python scripts/watch_gmail.py         # Run continuous watcher
    python scripts/watch_gmail.py --once  # Single scan only
    python scripts/watch_gmail.py --status # Show status only
    python scripts/watch_gmail.py --test  # Test IMAP connection

Requirements:
    - Gmail App Password (https://myaccount.google.com/apppasswords)
    - IMAP enabled on Gmail account
    - EMAIL_ADDRESS and EMAIL_PASSWORD in .env file
"""

import os
import sys
import imaplib
import email
import json
import time
import logging
import re
from datetime import datetime, timedelta
from email.header import decode_header
from pathlib import Path
from typing import Set, Dict, List, Optional, Tuple

# ============ LOAD ENVIRONMENT VARIABLES ============
# Load .env file to make credentials available
ENV_FILE = Path(__file__).parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Setup basic logging immediately
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)
# =======================================

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent
INBOX_PATH = PROJECT_ROOT / "AI_Employee_Vault" / "Inbox"
LOG_PATH = PROJECT_ROOT / "logs" / "gmail_watcher.log"
PROCESSED_EMAILS_DB = PROJECT_ROOT / "logs" / "processed_emails.json"
SCAN_INTERVAL = 60  # seconds between scans
IMAP_SERVER = "imap.gmail.com"
IMAP_PORT = 993
EMAIL_FOLDER = "INBOX"

# Time to look back for emails on first run (hours)
INITIAL_LOOKBACK_HOURS = 24

# Command line flags
ONCE_MODE = "--once" in sys.argv
STATUS_MODE = "--status" in sys.argv
TEST_MODE = "--test" in sys.argv
RECENT_MODE = "--recent" in sys.argv  # Get most recent emails regardless of date
# =======================================


def setup_logging():
    """Configure logging to file with timestamps."""
    log_dir = LOG_PATH.parent
    log_dir.mkdir(parents=True, exist_ok=True)

    # Configure console output for Windows compatibility
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(LOG_PATH, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)  # Also log to console
        ]
    )
    return logging.getLogger(__name__)


def load_processed_emails() -> Set[str]:
    """Load the database of previously processed email IDs."""
    if PROCESSED_EMAILS_DB.exists():
        try:
            with open(PROCESSED_EMAILS_DB, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return set(data.get("processed_ids", []))
        except (json.JSONDecodeError, IOError) as e:
            logger.warning(f"Could not load processed emails DB: {e}")
            return set()
    return set()


def save_processed_emails(processed_set: Set[str]) -> None:
    """Save the database of processed email IDs."""
    PROCESSED_EMAILS_DB.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = {
            "last_updated": datetime.now().isoformat(),
            "processed_ids": list(processed_set)
        }
        with open(PROCESSED_EMAILS_DB, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    except IOError as e:
        logger.error(f"Could not save processed emails DB: {e}")


def get_env_credentials() -> Tuple[str, str]:
    """Get email credentials from environment variables."""
    email_address = os.environ.get("EMAIL_ADDRESS")
    email_password = os.environ.get("EMAIL_PASSWORD")

    if not email_address or not email_password:
        print("ERROR: EMAIL_ADDRESS and EMAIL_PASSWORD environment variables required")
        print("Create a .env file with these credentials")
        print("Get an App Password from: https://myaccount.google.com/apppasswords")
        sys.exit(1)

    return email_address, email_password


def connect_to_imap(email_address: str, email_password: str) -> Optional[imaplib.IMAP4_SSL]:
    """Connect to Gmail IMAP server."""
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        mail.login(email_address, email_password)
        mail.select(EMAIL_FOLDER)
        logger.info(f"Connected to {IMAP_SERVER} as {email_address}")
        return mail
    except imaplib.IMAP4.error as e:
        logger.error(f"IMAP login failed: {e}")
        logger.error("Make sure you're using an App Password, not your regular password")
        logger.error("Get one at: https://myaccount.google.com/apppasswords")
        return None
    except Exception as e:
        logger.error(f"Connection error: {e}")
        return None


def decode_email_header(header: str) -> str:
    """Decode email header that may be encoded."""
    if not header:
        return ""

    decoded_parts = []
    for content, encoding in decode_header(header):
        if isinstance(content, bytes):
            try:
                decoded_parts.append(content.decode(encoding or 'utf-8', errors='replace'))
            except (LookupError, UnicodeDecodeError):
                decoded_parts.append(content.decode('utf-8', errors='replace'))
        else:
            decoded_parts.append(str(content))

    return "".join(decoded_parts)


def extract_email_body(msg: email.message.Message) -> str:
    """Extract plain text body from email message."""
    body = ""

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition", ""))

            # Skip attachments
            if "attachment" in content_disposition:
                continue

            # Get plain text
            if content_type == "text/plain":
                try:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        body = payload.decode(charset, errors='replace')
                        break
                except Exception as e:
                    logger.warning(f"Error decoding email body: {e}")
    else:
        # Not multipart, get the body directly
        try:
            payload = msg.get_payload(decode=True)
            if payload:
                charset = msg.get_content_charset() or 'utf-8'
                body = payload.decode(charset, errors='replace')
        except Exception as e:
            logger.warning(f"Error decoding email body: {e}")
            body = str(msg.get_payload())

    return body


def detect_priority(subject: str, body: str, from_address: str) -> str:
    """Detect task priority from email content."""
    subject_lower = subject.lower()
    body_lower = body.lower()

    # High priority indicators
    urgent_keywords = ["urgent", "asap", "immediately", "emergency", "critical"]
    if any(kw in subject_lower for kw in urgent_keywords):
        return "High"

    # Check for important senders
    important_domains = ["@boss", "@ceo", "@manager", "@important"]
    if any(domain in from_address.lower() for domain in important_domains):
        return "High"

    # Medium priority indicators
    medium_keywords = ["important", "priority", "review", "deadline"]
    if any(kw in subject_lower for kw in medium_keywords):
        return "Medium"

    return "Low"


def detect_task_type(subject: str, body: str) -> str:
    """Detect the type of task from email content."""
    subject_lower = subject.lower()
    body_lower = body.lower()
    content = subject_lower + " " + body_lower

    # Task type detection patterns
    patterns = {
        "Email": ["reply to", "respond to", "email back"],
        "Meeting": ["meeting", "call", "zoom", "schedule", "appointment"],
        "Document": ["document", "report", "proposal", "write", "draft"],
        "Review": ["review", "approve", "feedback", "check"],
        "Research": ["research", "find", "look up", "investigate"],
        "Technical": ["bug", "fix", "code", "develop", "implement"],
        "Sales": ["sales", "lead", "customer", "client", "quote"],
        "Admin": ["admin", "schedule", "organize", "file", "paperwork"]
    }

    for task_type, keywords in patterns.items():
        if any(kw in content for kw in keywords):
            return task_type

    return "General"


def clean_email_body(body: str) -> str:
    """Clean up email body by removing excessive whitespace and signatures."""
    # Remove excessive newlines
    body = re.sub(r'\n{3,}', '\n\n', body)

    # Remove common signature patterns
    signature_patterns = [
        r'\n--\s*\n.*$',
        r'\nBest regards,.*$',
        r'\nRegards,.*$',
        r'\nThanks,.*$',
        r'\nSent from my.*$',
    ]
    for pattern in signature_patterns:
        body = re.sub(pattern, '', body, flags=re.MULTILINE | re.DOTALL)

    return body.strip()


def create_task_from_email(msg: email.message.Message, email_id: str) -> Optional[str]:
    """Create a task markdown file from an email message."""

    # Extract email details
    subject = decode_email_header(msg.get("Subject", "No Subject"))
    from_header = decode_email_header(msg.get("From", "Unknown"))
    date_header = msg.get("Date", "")
    message_id = msg.get("Message-ID", email_id)

    # Get email addresses
    from_match = re.search(r'<(.+?)>', from_header)
    from_email = from_match.group(1) if from_match else from_header
    from_name = re.sub(r'<.*?>', '', from_header).strip()

    # Extract body
    body = extract_email_body(msg)
    body = clean_email_body(body)

    # Detect task properties
    priority = detect_priority(subject, body, from_email)
    task_type = detect_task_type(subject, body)

    # Create timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Create safe filename
    safe_subject = re.sub(r'[<>:"/\\|?*]', '-', subject)[:50]
    filename = f"email_{timestamp}_{safe_subject}.md"

    # Create task content
    task_content = f"""# {subject}

---

## Email Details

| Field | Value |
|-------|-------|
| **From** | {from_name} <{from_email}> |
| **Date** | {date_header} |
| **Message ID** | {message_id} |
| **Email ID** | {email_id} |

---

## Task Information

| Field | Value |
|-------|-------|
| **Task Type** | {task_type} |
| **Priority** | {priority} |
| **Source** | Gmail IMAP Watcher |
| **Created** | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} |

---

## Email Content

{body}

---

## Action Items

<!--
The AI should analyze the email content above and extract action items below.
Delete this section once action items are created.
-->

- [ ] Review email and determine required actions
- [ ] Respond to sender if needed

---

## Notes

<!-- Add any additional notes or context here -->

---

*This task was automatically created from an email by the Gmail IMAP Watcher.*
"""

    # Write task file to Inbox
    task_path = INBOX_PATH / filename

    try:
        with open(task_path, 'w', encoding='utf-8') as f:
            f.write(task_content)
        logger.info(f"Created task: {filename}")
        return filename
    except IOError as e:
        logger.error(f"Failed to create task file {filename}: {e}")
        return None


def fetch_recent_emails(mail: imaplib.IMAP4_SSL, processed_ids: Set[str]) -> List[Tuple[str, email.message.Message]]:
    """Fetch recent emails from the inbox."""
    try:
        if RECENT_MODE:
            # Get the most recent 10 emails for testing
            status, messages = mail.search(None, 'ALL')
            if status != "OK":
                logger.error("Email search failed")
                return []

            all_email_ids = messages[0].split()
            # Get the last 10 emails (most recent)
            email_ids = all_email_ids[-10:] if len(all_email_ids) > 10 else all_email_ids
            logger.info(f"Recent mode: Found {len(all_email_ids)} total emails, processing last {len(email_ids)}")
        else:
            # Normal mode - look at last 30 days
            search_date = (datetime.now() - timedelta(days=30)).strftime("%d-%b-%Y")
            status, messages = mail.search(None, f'(SINCE {search_date})')

            if status != "OK":
                logger.error("Email search failed")
                return []

            email_ids = messages[0].split()
            logger.info(f"Found {len(email_ids)} emails since {search_date}")

        # Fetch and parse emails
        new_emails = []
        for email_id in email_ids:
            # Skip if already processed
            if email_id.decode() in processed_ids:
                continue

            try:
                # Fetch email
                status, msg_data = mail.fetch(email_id, '(RFC822)')

                if status == "OK":
                    raw_email = msg_data[0][1]
                    msg = email.message_from_bytes(raw_email)
                    new_emails.append((email_id.decode(), msg))

            except Exception as e:
                logger.warning(f"Error fetching email {email_id}: {e}")
                continue

        return new_emails

    except Exception as e:
        logger.error(f"Error fetching emails: {e}")
        return []


def print_status():
    """Print current Gmail watcher status."""
    print()
    print("=" * 60)
    print("           GMAIL IMAP WATCHER STATUS")
    print("=" * 60)
    print()

    # Check credentials
    email_address = os.environ.get("EMAIL_ADDRESS", "Not set")
    masked_email = email_address[:3] + "***@" + email_address.split('@')[1] if '@' in email_address else email_address

    print(f"[Credentials]")
    print(f"  Email: {masked_email}")
    print(f"  Password: {'*** Set' if os.environ.get('EMAIL_PASSWORD') else 'Not set'}")
    print()

    # Check processed emails
    processed = load_processed_emails()
    print(f"[Database]")
    print(f"  File: {PROCESSED_EMAILS_DB}")
    print(f"  Processed emails: {len(processed)}")
    print()

    # Check log
    if LOG_PATH.exists():
        log_size = LOG_PATH.stat().st_size
        print(f"[Log]")
        print(f"  File: {LOG_PATH}")
        print(f"  Size: {log_size} bytes")
    else:
        print(f"[Log]")
        print(f"  No log file found")
    print()

    # Test connection
    print(f"[Connection Test]")
    print(f"  Server: {IMAP_SERVER}:{IMAP_PORT}")
    try:
        email_address, email_password = get_env_credentials()
        mail = connect_to_imap(email_address, email_password)
        if mail:
            print(f"  Status: [OK] Connected")
            try:
                mail.select(EMAIL_FOLDER)
                status, messages = mail.search(None, 'ALL')
                if status == "OK":
                    count = len(messages[0].split())
                    print(f"  Total emails in INBOX: {count}")
            except Exception as e:
                print(f"  Inbox check failed: {e}")
            finally:
                try:
                    mail.close()
                    mail.logout()
                except:
                    pass
        else:
            print(f"  Status: [FAILED] Connection failed")
    except Exception as e:
        print(f"  Status: [FAILED] {e}")

    print()
    print("=" * 60)
    print()


def test_connection():
    """Test IMAP connection and show detailed info."""
    print()
    print("=" * 60)
    print("           GMAIL IMAP CONNECTION TEST")
    print("=" * 60)
    print()

    try:
        email_address, email_password = get_env_credentials()
        print(f"Email: {email_address}")
        print(f"Server: {IMAP_SERVER}:{IMAP_PORT}")
        print()

        mail = connect_to_imap(email_address, email_password)
        if not mail:
            print("[FAILED] Connection failed")
            return False

        print("[OK] Connection successful!")
        print()

        # Get folder info
        try:
            status, folders = mail.list()
            if status == "OK":
                print("Available folders:")
                for folder in folders:
                    folder_name = folder.decode().split('"')[-2]
                    print(f"  - {folder_name}")
        except Exception as e:
            print(f"Could not list folders: {e}")

        print()
        mail.close()
        mail.logout()
        return True

    except Exception as e:
        print(f"[FAILED] Test failed: {e}")
        return False


def process_new_emails(processed_ids: Set[str]) -> int:
    """Connect to Gmail and process new emails."""
    # Get credentials
    email_address, email_password = get_env_credentials()

    # Connect to IMAP
    mail = connect_to_imap(email_address, email_password)
    if not mail:
        return 0

    try:
        # Fetch recent emails
        new_emails = fetch_recent_emails(mail, processed_ids)

        if not new_emails:
            logger.info("No new emails to process")
            return 0

        logger.info(f"Processing {len(new_emails)} new email(s)")

        # Process each email
        processed_count = 0
        for email_id, msg in new_emails:
            filename = create_task_from_email(msg, email_id)

            if filename:
                processed_ids.add(email_id)
                processed_count += 1
                logger.info(f"Processed email {email_id} -> {filename}")
            else:
                logger.warning(f"Skipped email {email_id}")

        # Save processed IDs
        if processed_count > 0:
            save_processed_emails(processed_ids)

        return processed_count

    finally:
        try:
            mail.close()
            mail.logout()
            logger.debug("Disconnected from IMAP server")
        except Exception as e:
            logger.warning(f"Error during disconnect: {e}")


def main():
    """Main Gmail watcher loop."""
    global logger

    # Status mode
    if STATUS_MODE:
        print_status()
        return

    # Test mode
    if TEST_MODE:
        if test_connection():
            print("\n[OK] Gmail IMAP is ready!")
            print("Run 'python scripts/watch_gmail.py' to start watching.")
            sys.exit(0)
        else:
            print("\n[FAILED] Gmail IMAP setup needs attention.")
            print("Make sure:")
            print("  1. You have an App Password from: https://myaccount.google.com/apppasswords")
            print("  2. IMAP is enabled in Gmail Settings")
            print("  3. EMAIL_ADDRESS and EMAIL_PASSWORD are set in .env")
            sys.exit(1)

    # Add file handler for logging
    log_dir = LOG_PATH.parent
    log_dir.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(LOG_PATH, encoding='utf-8')
    file_handler.setFormatter(logging.Formatter('%(asctime)s | %(levelname)s | %(message)s'))
    logger.addHandler(file_handler)

    logger.info("=" * 60)
    logger.info("Gmail IMAP Watcher Started")
    logger.info(f"Inbox Path: {INBOX_PATH}")
    logger.info(f"Scan Interval: {SCAN_INTERVAL}s")
    logger.info(f"Once Mode: {ONCE_MODE}")
    logger.info("=" * 60)

    # Ensure Inbox exists
    INBOX_PATH.mkdir(parents=True, exist_ok=True)

    # Load processed emails database
    processed_emails = load_processed_emails()
    logger.info(f"Loaded {len(processed_emails)} previously processed emails")

    try:
        while True:
            logger.info("-" * 40)
            logger.info("Starting email scan...")

            # Process new emails
            new_count = process_new_emails(processed_emails)

            if new_count > 0:
                logger.info(f"[OK] Created {new_count} task(s) from email(s)")
            else:
                logger.info("No new emails to process")

            # Exit if once mode
            if ONCE_MODE:
                logger.info("Once mode complete. Exiting.")
                break

            # Sleep before next scan
            logger.debug(f"Sleeping {SCAN_INTERVAL}s until next scan...")
            time.sleep(SCAN_INTERVAL)

    except KeyboardInterrupt:
        logger.info("Watcher stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
