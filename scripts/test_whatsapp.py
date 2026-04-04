#!/usr/bin/env python3
"""
Test WhatsApp session - Check if logged in
"""
import os
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(__file__).parent.parent
WHATSAPP_SESSION_PATH = os.environ.get("WHATSAPP_SESSION_PATH",
                                         PROJECT_ROOT / "whatsapp_session")

print("Testing WhatsApp session...")
print(f"Session path: {WHATSAPP_SESSION_PATH}")
print()

with sync_playwright() as p:
    session_path = Path(WHATSAPP_SESSION_PATH)

    browser = p.chromium.launch_persistent_context(
        user_data_dir=str(session_path),
        headless=False,
        args=['--no-sandbox', '--disable-setuid-sandbox']
    )

    page = browser.new_page()
    print("Opening WhatsApp Web...")
    page.goto('https://web.whatsapp.com', timeout=60000)

    # Wait a bit to see what loads
    time.sleep(5)

    # Check if we see QR code or chat list
    try:
        # Look for QR code (means not logged in)
        qr_code = page.query_selector('canvas[aria-label="Scan this QR code to link a device"]')
        if qr_code:
            print("STATUS: QR CODE visible - NOT LOGGED IN")
            print("ACTION: Please run setup script again and scan the QR code")
        else:
            # Look for chat list (means logged in)
            chat_list = page.query_selector('[data-testid="chat-list"]')
            if chat_list:
                print("STATUS: LOGGED IN! Session is working")
            else:
                print("STATUS: Unknown state - WhatsApp still loading")
    except Exception as e:
        print(f"ERROR: {e}")

    print()
    print("Browser will close in 10 seconds...")
    time.sleep(10)
    browser.close()

print("Test complete!")
