#!/usr/bin/env python3
"""
Gmail Send - Send real emails via SMTP with TLS.

Platinum Tier Features:
- DRY_RUN mode for testing
- Rate limiting (max 10/hour)
- Audit logging
"""

import os
import sys
import smtplib
import argparse
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path

# Add scripts to path for security module
sys.path.insert(0, str(Path(__file__).parent))
try:
    from security import is_dry_run, log_dry_run, rate_limit_check, log_action
except ImportError:
    # Fallback if security module not available
    def is_dry_run(): return os.environ.get("DRY_RUN", "false").lower() == "true"
    def log_dry_run(action, details): print(f"[DRY RUN] {action}: {details}")
    def rate_limit_check(action): return (True, "OK")
    def log_action(*args, **kwargs): pass


def send_email(to_address, subject, body):
    """Send email via Gmail SMTP with TLS."""
    email_address = os.environ.get("EMAIL_ADDRESS")
    email_password = os.environ.get("EMAIL_PASSWORD")

    if not email_address or not email_password:
        print("ERROR: EMAIL_ADDRESS and EMAIL_PASSWORD environment variables required")
        sys.exit(1)

    # Check DRY_RUN mode
    if is_dry_run():
        log_dry_run("send_email", {
            "to": to_address,
            "subject": subject,
            "body": body[:100] + "..." if len(body) > 100 else body
        })
        log_action("email", to_address, {"subject": subject}, result="dry_run")
        print("DRY_RUN: Would send email")
        sys.exit(0)

    # Check rate limit
    allowed, message = rate_limit_check("email")
    if not allowed:
        print(f"RATE_LIMIT: {message}")
        log_action("email", to_address, {"subject": subject}, result="rate_limited")
        sys.exit(1)

    try:
        msg = MIMEMultipart()
        msg["From"] = email_address
        msg["To"] = to_address
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(email_address, email_password)
            server.send_message(msg)

        print("EMAIL_SENT")
        log_action("email", to_address, {"subject": subject}, result="success")
        sys.exit(0)

    except smtplib.SMTPAuthenticationError:
        print("ERROR: Authentication failed - check EMAIL_ADDRESS and EMAIL_PASSWORD")
        log_action("email", to_address, {"subject": subject}, result="auth_error")
        sys.exit(1)
    except smtplib.SMTPException as e:
        print(f"ERROR: SMTP error - {e}")
        log_action("email", to_address, {"subject": subject}, result=f"smtp_error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        log_action("email", to_address, {"subject": subject}, result=f"error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Send email via Gmail SMTP")
    parser.add_argument("--to", required=True, help="Recipient email address")
    parser.add_argument("--subject", required=True, help="Email subject")
    parser.add_argument("--body", required=True, help="Email body content")
    args = parser.parse_args()

    send_email(args.to, args.subject, args.body)
