#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WhatsApp Session Setup - Fixed Version
======================================
Properly sets up WhatsApp Web session with extended QR scan time

USAGE:
    python scripts/whatsapp_setup_fixed.py

FEATURES:
    - Keeps browser open for 45 minutes for QR scanning
    - Properly saves session to prevent re-login
    - Handles profile authentication errors
    - Creates persistent session directory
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

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("ERROR: Playwright not installed!")
    print("Run: pip install playwright")
    print("Then: playwright install chromium")
    sys.exit(1)

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
SESSION_PATH = PROJECT_ROOT / "whatsapp_session"
QR_SCAN_MINUTES = 45  # Keep browser open for 45 minutes as requested
STATUS_FILE = PROJECT_ROOT / "logs" / "whatsapp_session_status.json"

def print_header(text):
    """Print formatted header."""
    print()
    print("=" * 60)
    print(f"  {text}")
    print("=" * 60)
    print()

def print_step(step, text):
    """Print formatted step."""
    print(f"  [STEP {step}] {text}")

def save_session_status(status):
    """Save session status to file."""
    STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
    status_data = {
        "timestamp": datetime.now().isoformat(),
        "status": status,
        "session_path": str(SESSION_PATH)
    }
    STATUS_FILE.write_text(json.dumps(status_data, indent=2))

def check_session_exists():
    """Check if a valid session already exists."""
    session_cookies = SESSION_PATH / "Default" / "Cookies"
    session_local_storage = SESSION_PATH / "Default" / "Local Storage"

    if session_cookies.exists() and session_local_storage.exists():
        # Check if session is recent (within 30 days)
        import stat
        mtime = session_cookies.stat().st_mtime
        age_days = (time.time() - mtime) / 86400

        if age_days < 30:
            return True, f"Found valid session ({int(age_days)} days old)"

    return False, "No valid session found"

def setup_whatsapp_session():
    """Main setup function."""
    print_header("WHATSAPP SESSION SETUP - FIXED VERSION")

    # Check if session already exists
    exists, message = check_session_exists()
    if exists:
        print(f"  INFO: {message}")
        print()
        response = input("  Existing session found. Use it? (y/n): ").lower()
        if response == 'y':
            print("  Using existing session...")
            return True
        else:
            print("  Creating new session...")

    print("  This will:")
    print("    1. Open Chrome browser with WhatsApp Web")
    print(f"    2. Keep it open for {QR_SCAN_MINUTES} minutes")
    print("    3. Wait for you to scan QR code")
    print("    4. Save session automatically")
    print()

    input("  Press ENTER to start...")
    print()

    print_step(1, "Creating session directory...")
    SESSION_PATH.mkdir(parents=True, exist_ok=True)
    print(f"  Created: {SESSION_PATH}")

    print_step(2, "Starting browser...")

    try:
        with sync_playwright() as p:
            # Launch with persistent context (saves session)
            context = p.chromium.launch_persistent_context(
                user_data_dir=str(SESSION_PATH),
                headless=False,  # Must be visible for QR scanning
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-infobars',
                    '--disable-extensions',
                    '--start-maximized'
                ],
                viewport=None,  # Use full screen
                locale='en-US',
                timezone_id='America/New_York'
            )

            print_step(3, "Opening WhatsApp Web...")

            # Create or get existing page
            if len(context.pages) > 0:
                page = context.pages[0]
            else:
                page = context.new_page()

            page.goto('https://web.whatsapp.com', timeout=60000)

            print_step(4, f"Waiting for login (up to {QR_SCAN_MINUTES} minutes)...")

            # Poll for successful login
            scan_start = time.time()
            logged_in = False
            status_interval = 0

            while (time.time() - scan_start) < (QR_SCAN_MINUTES * 60):
                try:
                    # Check for QR code (not logged in yet)
                    qr_selector = 'canvas[aria-label*="Scan this QR code"], canvas[aria-label*="Scan QR"]'

                    # Check for successful login indicators
                    login_success_indicators = [
                        '[data-testid="chat-list"]',  # Main chat list
                        '[role="application"]',        # Main app
                        'div[contenteditable="true"]', # Message input (appears after login)
                        '._3aus7',                     # Alternative selector
                    ]

                    # Try to find any success indicator
                    for indicator in login_success_indicators:
                        try:
                            element = page.wait_for_selector(indicator, timeout=5000)
                            if element:
                                logged_in = True
                                print()
                                print("  SUCCESS! WhatsApp Web is loaded and logged in!")
                                print(f"  Session saved to: {SESSION_PATH}")
                                save_session_status("logged_in")
                                break
                        except:
                            continue

                    if logged_in:
                        break

                    # Show status every 30 seconds
                    if (time.time() - scan_start) - status_interval > 30:
                        status_interval = time.time() - scan_start
                        elapsed = int(status_interval)
                        remaining = QR_SCAN_MINUTES * 60 - elapsed
                        print(f"  Status: Waiting for QR scan... Elapsed: {elapsed}s, Remaining: {remaining}s")

                    time.sleep(5)  # Check every 5 seconds

                except PlaywrightTimeout:
                    continue
                except Exception as e:
                    print(f"  Warning: {e}")
                    time.sleep(5)

            if not logged_in:
                print()
                print("  WARNING: Could not confirm login within time limit.")
                print("  Session may still be valid - try running test.")

            print_step(5, "Keeping browser open for verification...")
            print(f"  Browser will stay open for {QR_SCAN_MINUTES} minutes total.")
            print("  You can verify WhatsApp is working and close early if desired.")
            print("  Press Ctrl+C in this terminal to close early.")

            # Calculate remaining time
            elapsed = time.time() - scan_start
            remaining_time = max(0, (QR_SCAN_MINUTES * 60) - elapsed)

            # Keep browser open for remaining time or until interrupted
            try:
                # Wait in smaller increments so we can check status
                while remaining_time > 0:
                    time.sleep(min(60, remaining_time))  # Sleep in 1-minute chunks
                    remaining_time -= 60
                    if remaining_time > 0:
                        print(f"  Browser will auto-close in {int(remaining_time)} seconds...")
            except KeyboardInterrupt:
                print()
                print("  Early close requested by user.")

            # Close context (saves session)
            context.close()
            print_step(6, "Session saved!")

    except KeyboardInterrupt:
        print()
        print("  Setup interrupted by user.")
        return False

    except Exception as e:
        print(f"  ERROR: {e}")
        save_session_status(f"error: {e}")
        return False

    return True

def print_next_steps():
    """Print next steps."""
    print_header("SETUP COMPLETE!")

    print("  Your WhatsApp session has been saved.")
    print()
    print("  Next steps:")
    print()
    print("  1. Test the session:")
    print("     python scripts/whatsapp_test_fixed.py")
    print()
    print("  2. Run WhatsApp watcher (one-time):")
    print("     python scripts/whatsapp_watcher.py --once")
    print()
    print("  3. Run WhatsApp watcher (daemon):")
    print("     python scripts/whatsapp_watcher.py --daemon")
    print()
    print("  Session location:")
    print(f"     {SESSION_PATH}")
    print()

def main():
    """Main entry point."""
    try:
        success = setup_whatsapp_session()

        if success:
            print_next_steps()
            return 0
        else:
            print()
            print("  Setup failed. Please try again.")
            return 1

    except Exception as e:
        print(f"  FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
