#!/usr/bin/env python3
"""
WhatsApp Setup - First-time QR code scanning

Run this once to authenticate WhatsApp Web.
After scanning, the session is saved for future automation.
"""

import os
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(__file__).parent.parent
WHATSAPP_SESSION_PATH = os.environ.get("WHATSAPP_SESSION_PATH",
                                         PROJECT_ROOT / "whatsapp_session")

def setup_whatsapp():
    """Open WhatsApp Web and wait for QR code scan."""
    print("=" * 50)
    print("WhatsApp Setup - QR Code Scanner")
    print("=" * 50)
    print()
    print("INSTRUCTIONS:")
    print("1. Browser will open with WhatsApp Web")
    print("2. Open WhatsApp on your phone")
    print("3. Tap: Menu -> Linked Devices -> Link a Device")
    print("4. Scan the QR code on screen")
    print()
    print("Browser will stay open for 60 seconds...")
    print("After scanning, your session is saved automatically!")
    print()

    with sync_playwright() as p:
        # Create session directory
        session_path = Path(WHATSAPP_SESSION_PATH)
        session_path.mkdir(parents=True, exist_ok=True)

        # Launch browser with persistent context (saves session)
        browser = p.chromium.launch_persistent_context(
            user_data_dir=str(session_path),
            headless=False,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )

        page = browser.new_page()
        page.goto('https://web.whatsapp.com')

        print("Browser opened! Please scan the QR code NOW...")
        print()

        # Wait for user to scan (60 seconds should be enough)
        for i in range(60, 0, -10):
            print(f"Waiting... {i} seconds remaining")
            time.sleep(10)

        print()
        print("Session saved! You can now use WhatsApp automation.")
        browser.close()

    print()
    print("WhatsApp setup complete!")
    print(f"Session saved to: {WHATSAPP_SESSION_PATH}")
    print()
    print("Now run the watcher:")
    print("  python scripts/whatsapp_watcher.py --daemon")

if __name__ == "__main__":
    setup_whatsapp()
