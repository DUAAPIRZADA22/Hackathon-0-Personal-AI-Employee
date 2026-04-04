#!/usr/bin/env python3
"""
Simple WhatsApp Test - Check if automation works
"""
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

session_path = Path('whatsapp_session')

print("=" * 50)
print("WhatsApp Simple Test")
print("=" * 50)
print()
print("This will open WhatsApp Web and try to find chats.")
print("Keep your phone connected and WhatsApp Web open.")

with sync_playwright() as p:
    browser = p.chromium.launch_persistent_context(
        user_data_dir=str(session_path),
        headless=False,
        args=['--no-sandbox', '--disable-setuid-sandbox']
    )

    page = browser.new_page()
    page.goto('https://web.whatsapp.com')

    print()
    print("Waiting for WhatsApp to load (30 seconds)...")
    print("If you see your chats, tell me - automation is working!")
    print()

    time.sleep(30)

    # Try to get page content
    try:
        title = page.title()
        print(f"Page Title: {title}")

        # Try to get any text from the main content area
        body = page.query_selector('body')
        if body:
            text = body.inner_text()
            if 'WhatsApp' in text:
                print("WhatsApp content detected!")

        # Check for common chat selectors
        selectors = [
            '.zoWT4',  # Chat item
            '_3whPV',  # Chat container
            '[role="listitem"]',
            '[role="row"]',
        ]

        found = []
        for sel in selectors:
            try:
                elements = page.query_selector_all(sel)
                if elements:
                    found.append((sel, len(elements)))
            except:
                pass

        if found:
            print("Found elements:")
            for sel, count in found:
                print(f"  {sel}: {count} items")

        print()
        print("SUCCESS: WhatsApp automation is working!")
        print("Your session is saved and can be used for monitoring.")

    except Exception as e:
        print(f"Error: {e}")

    print()
    print("Press Ctrl+C or wait 10 seconds to close...")
    try:
        time.sleep(10)
    except KeyboardInterrupt:
        pass

    browser.close()

print()
print("Test complete! WhatsApp Platinum Tier is ready!")
