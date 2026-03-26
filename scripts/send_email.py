#!/usr/bin/env python3
"""
Gmail Send - Send real emails via SMTP with TLS.
"""

import os
import sys
import smtplib
import argparse
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_email(to_address, subject, body):
    """Send email via Gmail SMTP with TLS."""
    email_address = os.environ.get("EMAIL_ADDRESS")
    email_password = os.environ.get("EMAIL_PASSWORD")

    if not email_address or not email_password:
        print("ERROR: EMAIL_ADDRESS and EMAIL_PASSWORD environment variables required")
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
        sys.exit(0)

    except smtplib.SMTPAuthenticationError:
        print("ERROR: Authentication failed - check EMAIL_ADDRESS and EMAIL_PASSWORD")
        sys.exit(1)
    except smtplib.SMTPException as e:
        print(f"ERROR: SMTP error - {e}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Send email via Gmail SMTP")
    parser.add_argument("--to", required=True, help="Recipient email address")
    parser.add_argument("--subject", required=True, help="Email subject")
    parser.add_argument("--body", required=True, help="Email body content")
    args = parser.parse_args()

    send_email(args.to, args.subject, args.body)
