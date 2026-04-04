#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WhatsApp Session Test - Fixed Version
======================================
Tests if WhatsApp session is working properly

USAGE:
    python scripts/whatsapp_test_fixed.py
"""

import os
import sys
import time
import json
from pathlib import Path
from datetime import datetime

# Fix Windows encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

PROJECT_ROOT = Path(__file__).parent.parent
SESSION_PATH = PROJECT_ROOT / "whatsapp_session"
STATUS_FILE = PROJECT_ROOT / "logs" / "whatsapp_session_status.json"

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("ERROR: Playwright not installed!")
    print("Run: pip install playwright")
    print("Then: playwright install chromium")
    sys.exit(1)

def print_header(text):
    """Print formatted header."""
    print()
    print("=" * 60)
    print(f"  {text}")
    print("=" * 60)
    print()

def check_session_files():
    """Check if session files exist."""
    print("Checking session files...")
    print()

    required_files = [
        SESSION_PATH / "Default" / "Cookies",
        SESSION_PATH / "Default" / "Local Storage" / "leveldb",
        SESSION_PATH / "Default" / "Preferences",
    ]

    found = []
    missing = []

    for file_path in required_files:
        if file_path.exists():
            size = file_path.stat().st_size if file_path.is_file() else "dir"
            found.append((file_path.relative_to(SESSION_PATH), size))
        else:
            missing.append(file_path.relative_to(SESSION_PATH))

    print(f"Session path: {SESSION_PATH}")
    print()

    if found:
        print("Found session files:")
        for path, size in found:
            print(f"  {path} ({size})")
        print()

    if missing:
        print("Missing session files:")
        for path in missing:
            print(f"  {path}")
        print()

    return len(found) >= 2  # At least cookies and storage needed

def test_whatsapp_login():
    """Test if WhatsApp login works."""
    print("Testing WhatsApp login...")
    print()

    try:
        with sync_playwright() as p:
            # Launch with persistent context (uses saved session)
            context = p.chromium.launch_persistent_context(
                user_data_dir=str(SESSION_PATH),
                headless=False,  # Visible for debugging
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                ]
            )

            # Get or create page
            if len(context.pages) > 0:
                page = context.pages[0]
            else:
                page = context.new_page()

            print("Opening WhatsApp Web...")
            page.goto('https://web.whatsapp.com', timeout=60000)

            # Wait for page load
            time.sleep(5)

            # Check authentication status
            success = False
            needs_qr = False
            error_msg = None

            # Check for QR code (needs login)
            try:
                qr_selectors = [
                    'canvas[aria-label*="Scan this QR code"]',
                    'canvas[aria-label*="Scan QR"]',
                    'canvas[aria-label*="QR"]',
                ]

                for selector in qr_selectors:
                    try:
                        qr = page.wait_for_selector(selector, timeout=5000)
                        if qr:
                            needs_qr = True
                            print()
                            print("STATUS: QR CODE VISIBLE")
                            print()
                            print("Action required:")
                            print("  1. Run setup script: python scripts/whatsapp_setup_fixed.py")
                            print("  2. Scan the QR code with your phone")
                            print("  3. Wait for session to save")
                            print()
                            break
                    except:
                        continue
            except Exception as e:
                pass

            # Check for successful login indicators
            if not needs_qr:
                try:
                    # Multiple success indicators
                    success_indicators = [
                        ('chat-list', '[data-testid="chat-list"]'),
                        ('main-app', '[role="application"]'),
                        ('message-input', 'div[contenteditable="true"]'),
                        ('chat-container', '._3aus7'),
                    ]

                    for name, selector in success_indicators:
                        try:
                            element = page.wait_for_selector(selector, timeout=10000)
                            if element:
                                success = True
                                print()
                                print("SUCCESS: LOGGED IN!")
                                print()
                                print(f"  Found: {name}")
                                print()

                                # Get page title
                                title = page.title()
                                print(f"  Page title: {title}")
                                print()

                                # Count chats if possible
                                try:
                                    chats = page.query_selector_all('[role="row"]')
                                    print(f"  Chats found: {len(chats)}")
                                except:
                                    pass

                                break
                        except:
                            continue

                    if not success:
                        error_msg = "Page loaded but no success indicators found"

                except Exception as e:
                    error_msg = f"Error checking login: {e}"

            # Check for profile error
            try:
                # Look for common error messages
                error_selectors = [
                    'text="Profile error"',
                    'text="Unable to load profile"',
                    'text="Something went wrong"',
                    '[data-testid="error"]',
                ]

                for selector in error_selectors:
                    try:
                        error = page.query_selector(selector)
                        if error:
                            error_msg = f"Profile/Authentication error detected"
                            print()
                            print("WARNING: Profile error detected!")
                            print()
                            print("Possible causes:")
                            print("  - Session expired (run setup again)")
                            print("  - Network connectivity issue")
                            print("  - WhatsApp server issue")
                            print()
                            break
                    except:
                        continue
            except:
                pass

            print("Browser will stay open for 15 seconds for verification...")
            print("You can verify WhatsApp is working.")
            print()

            time.sleep(15)

            context.close()

            # Save status
            status_data = {
                "timestamp": datetime.now().isoformat(),
                "success": success,
                "needs_qr": needs_qr,
                "error": error_msg
            }
            STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
            STATUS_FILE.write_text(json.dumps(status_data, indent=2))

            return success, needs_qr, error_msg

    except Exception as e:
        error_msg = f"Fatal error: {e}"
        print(f"ERROR: {error_msg}")
        return False, False, error_msg

def main():
    """Main entry point."""
    print_header("WHATSAPP SESSION TEST")

    # Check session files
    files_ok = check_session_files()

    if not files_ok:
        print("Session files missing or incomplete.")
        print()
        print("Run setup first:")
        print("  python scripts/whatsapp_setup_fixed.py")
        print()
        return 1

    # Test login
    success, needs_qr, error = test_whatsapp_login()

    print()
    print("=" * 60)
    print("  TEST RESULT")
    print("=" * 60)
    print()

    if success:
        print("  WhatsApp session is WORKING!")
        print()
        print("  You can now:")
        print("    - Run watcher: python scripts/whatsapp_watcher.py --once")
        print("    - Start daemon: python scripts/whatsapp_watcher.py --daemon")
        print()
        return 0
    elif needs_qr:
        print("  QR code scan required.")
        print()
        print("  Run setup:")
        print("    python scripts/whatsapp_setup_fixed.py")
        print()
        return 1
    else:
        print(f"  Test failed: {error}")
        print()
        print("  Troubleshooting:")
        print("    1. Run setup again: python scripts/whatsapp_setup_fixed.py")
        print("    2. Make sure phone has internet")
        print("    3. Check WhatsApp Web is accessible")
        print()
        return 1

if __name__ == "__main__":
    sys.exit(main())
