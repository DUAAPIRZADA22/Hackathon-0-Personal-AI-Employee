#!/usr/bin/env python3
"""
WhatsApp Send Skill - Send messages via WhatsApp Business API.

Usage:
    python whatsapp_send.py --to "1234567890" --message "Hello"
    python whatsapp_send.py --to "1234567890" --message "Test" --dry-run
"""

import os
import sys
import argparse
import requests
from datetime import datetime
from pathlib import Path

# Load environment variables
ENV_FILE = Path(__file__).parent.parent.parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Add scripts to path for security module
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "scripts"))
try:
    from security import is_dry_run, log_dry_run, rate_limit_check, log_action
except ImportError:
    def is_dry_run(): return os.environ.get("DRY_RUN", "false").lower() == "true"
    def log_dry_run(action, details): print(f"[DRY RUN] {action}: {details}")
    def rate_limit_check(action): return (True, "OK")
    def log_action(*args, **kwargs): pass

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
WHATSAPP_LOG = PROJECT_ROOT / "AI_Employee_Vault" / "Logs" / "whatsapp.log"
WHATSAPP_LOG.parent.mkdir(parents=True, exist_ok=True)

PHONE_NUMBER_ID = os.environ.get("WHATSAPP_PHONE_NUMBER_ID")
ACCESS_TOKEN = os.environ.get("WHATSAPP_ACCESS_TOKEN")

MAX_MESSAGE_LENGTH = 4096  # WhatsApp limit


def validate_message(content: str) -> tuple[bool, str]:
    """Validate message content."""
    if not content or not content.strip():
        return False, "Message cannot be empty"

    if len(content) > MAX_MESSAGE_LENGTH:
        return False, f"Message too long: {len(content)} characters (max {MAX_MESSAGE_LENGTH})"

    return True, "OK"


def validate_phone_number(number: str) -> tuple[bool, str]:
    """Validate phone number."""
    # Remove spaces, dashes, plus sign
    clean_number = number.replace(" ", "").replace("-", "").replace("+", "")

    if not clean_number.isdigit():
        return False, "Phone number must contain only digits"

    if len(clean_number) < 10 or len(clean_number) > 15:
        return False, "Phone number must be 10-15 digits"

    return True, clean_number


def log_whatsapp_action(to_number: str, content: str, status: str, message_id: str = ""):
    """Log WhatsApp action to file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    log_entry = {
        "timestamp": timestamp,
        "action": "whatsapp_send",
        "to": to_number,
        "content": content[:100] + "..." if len(content) > 100 else content,
        "status": status,
        "message_id": message_id
    }

    with open(WHATSAPP_LOG, 'a', encoding='utf-8') as f:
        f.write(f"{timestamp} | {status.upper()} | To: {to_number} | {content[:50]}...\n")


def send_whatsapp_message(to_number: str, content: str) -> dict:
    """Send WhatsApp message via API."""

    # Check DRY_RUN mode first
    if is_dry_run():
        log_dry_run("whatsapp_send", {
            "to": to_number,
            "content": content[:100] + "..." if len(content) > 100 else content,
            "length": len(content)
        })
        log_action("whatsapp", to_number, {"content_length": len(content)}, result="dry_run")
        return {"success": True, "dry_run": True}

    # Check rate limit
    allowed, message = rate_limit_check("whatsapp")
    if not allowed:
        log_action("whatsapp", to_number, {"content_length": len(content)}, result="rate_limited")
        return {"success": False, "error": message}

    if not PHONE_NUMBER_ID:
        return {
            "success": False,
            "error": "WHATSAPP_PHONE_NUMBER_ID not configured"
        }

    if not ACCESS_TOKEN:
        return {
            "success": False,
            "error": "WHATSAPP_ACCESS_TOKEN not configured"
        }

    # Validate phone number
    valid, result = validate_phone_number(to_number)
    if not valid:
        return {"success": False, "error": result}
    to_number = result

    # Validate message
    valid, result = validate_message(content)
    if not valid:
        return {"success": False, "error": result}

    try:
        url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"

        payload = {
            "messaging_product": "whatsapp",
            "to": to_number,
            "type": "text",
            "text": {"body": content}
        }

        headers = {
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }

        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code in [200, 201]:
            data = response.json()
            message_id = data.get("messages", [{}])[0].get("id")

            log_whatsapp_action(to_number, content, "success", message_id)
            log_action("whatsapp", to_number, {"content_length": len(content)}, result="success")

            return {
                "success": True,
                "message_id": message_id,
                "to": to_number
            }
        else:
            error_msg = response.text
            log_whatsapp_action(to_number, content, f"failed: {error_msg}")
            log_action("whatsapp", to_number, {"content_length": len(content)}, result=f"failed: {error_msg}")

            return {
                "success": False,
                "error": f"HTTP {response.status_code}: {error_msg}"
            }

    except Exception as e:
        log_whatsapp_action(to_number, content, f"error: {str(e)}")
        log_action("whatsapp", to_number, {"content_length": len(content)}, result=f"error: {str(e)}")
        return {"success": False, "error": str(e)}


def get_activity_summary():
    """Get WhatsApp activity summary."""
    if not WHATSAPP_LOG.exists():
        return {"messages_sent": 0, "recent_activity": []}

    content = WHATSAPP_LOG.read_text(encoding='utf-8')
    messages_sent = content.count("SUCCESS")

    # Get recent activity
    recent = []
    for line in content.split('\n')[-20:]:
        if line.strip():
            recent.append(line)

    return {
        "messages_sent": messages_sent,
        "recent_activity": recent[-10:],
        "log_file": str(WHATSAPP_LOG)
    }


def main():
    parser = argparse.ArgumentParser(description="WhatsApp Send Skill")
    parser.add_argument("--to", help="Phone number (with country code, no + sign)")
    parser.add_argument("--message", help="Message content")
    parser.add_argument("--dry-run", action="store_true", help="Validate without sending")
    parser.add_argument("--status", action="store_true", help="Show activity summary")
    args = parser.parse_args()

    if args.status:
        summary = get_activity_summary()
        print("WhatsApp Activity Summary:")
        print(f"  Messages Sent: {summary['messages_sent']}")
        print(f"  Log File: {summary['log_file']}")
        return 0

    if not args.to or not args.message:
        parser.print_help()
        return 1

    content = args.message.strip()
    to_number = args.to

    # Validate
    valid, msg = validate_phone_number(to_number)
    if not valid:
        print(f"[ERROR] {msg}")
        return 1

    valid, msg = validate_message(content)
    if not valid:
        print(f"[ERROR] {msg}")
        return 1

    if args.dry_run:
        print(f"[DRY RUN] Message is valid ({len(content)} characters)")
        print(f"  To: {to_number}")
        print(f"  Content: {content[:100]}...")
        print(f"\n[OK] Would send successfully")
        return 0

    # Send message
    print(f"[WHATSAPP] Sending message to {to_number} ({len(content)} characters)...")

    result = send_whatsapp_message(to_number, content)

    if result["success"]:
        print(f"[SUCCESS] Message sent!")
        print(f"  Message ID: {result.get('message_id')}")
        print(f"  To: {result.get('to')}")
        return 0
    else:
        print(f"[FAILED] {result.get('error')}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
