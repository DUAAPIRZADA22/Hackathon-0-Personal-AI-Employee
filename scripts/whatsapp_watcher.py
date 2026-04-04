#!/usr/bin/env python3
"""
WhatsApp Watcher - Monitor WhatsApp for urgent messages.

Uses Playwright to monitor WhatsApp Web for new messages containing
keywords like: urgent, asap, invoice, payment, help

USAGE:
    # Run once
    python whatsapp_watcher.py --once

    # Run continuously (daemon)
    python whatsapp_watcher.py --daemon

    # Run with custom interval
    python whatsapp_watcher.py --daemon --interval 30

SETUP:
    1. Install Playwright: pip install playwright
    2. Install browsers: playwright install chromium
    3. Login to WhatsApp Web once manually to create session
    4. Set WHATSAPP_SESSION_PATH in .env

NOTE: This uses WhatsApp Web automation. Be aware of WhatsApp's ToS.
Consider using official WhatsApp Business API for production.
"""

import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Import base watcher
from base_watcher import BaseWatcher, run_watcher, VAULT_ROOT, LOG_DIR

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
WHATSAPP_SESSION_PATH = os.environ.get("WHATSAPP_SESSION_PATH",
                                         PROJECT_ROOT / "whatsapp_session")

# Keywords to watch for
URGENT_KEYWORDS = [
    'urgent', 'asap', 'invoice', 'payment', 'help',
    'important', 'emergency', 'deadline', 'problem'
]


class WhatsAppWatcher(BaseWatcher):
    """Monitor WhatsApp Web for urgent messages."""

    def __init__(self, vault_path: Path = VAULT_ROOT, check_interval: int = 30,
                 session_path: str = None, **kwargs):
        super().__init__(
            vault_path=vault_path,
            check_interval=check_interval,
            name="WhatsAppWatcher",
            **kwargs
        )
        self.session_path = Path(session_path or WHATSAPP_SESSION_PATH)
        self.processed_messages = set()
        self._load_processed_messages()

    def _load_processed_messages(self):
        """Load list of already processed message IDs."""
        tracker_file = LOG_DIR / "whatsapp_processed.json"
        if tracker_file.exists():
            try:
                data = json.loads(tracker_file.read_text())
                self.processed_messages = set(data.get('messages', []))
                self.logger.info(f"Loaded {len(self.processed_messages)} processed messages")
            except Exception as e:
                self.logger.warning(f"Could not load tracker: {e}")

    def _save_processed_messages(self):
        """Save list of processed message IDs."""
        tracker_file = LOG_DIR / "whatsapp_processed.json"
        try:
            tracker_file.write_text(json.dumps({
                'last_updated': datetime.now().isoformat(),
                'messages': list(self.processed_messages)
            }))
        except Exception as e:
            self.logger.error(f"Could not save tracker: {e}")

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """Check WhatsApp Web for new urgent messages."""
        items = []

        try:
            with sync_playwright() as p:
                # Ensure session directory exists
                self.session_path.mkdir(parents=True, exist_ok=True)

                # Launch browser with persistent context (keeps session)
                # Use more reliable arguments for session persistence
                context = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,  # Visible mode for reliability
                    args=[
                        '--no-sandbox',
                        '--disable-setuid-sandbox',
                        '--disable-infobars',
                        '--disable-features=VizDisplayCompositor'
                    ],
                    # Important: Keep these settings for session to work
                    accept_downloads=False,
                    ignore_default_args=['--enable-automation'],
                )

                try:
                    # Use existing page if available (helps with session)
                    if len(context.pages) > 0:
                        page = context.pages[0]
                    else:
                        page = context.new_page()

                    # Set default timeout and navigation
                    page.set_default_timeout(90000)

                    self.logger.info("Navigating to WhatsApp Web...")
                    page.goto('https://web.whatsapp.com', timeout=90000, wait_until='domcontentloaded')

                    # Wait for page to load
                    page.wait_for_selector('body', timeout=30000)

                    import time
                    time.sleep(5)  # Initial wait

                    # Check if QR code is shown (session not working)
                    try:
                        qr_selectors = [
                            'canvas[aria-label*="Scan this QR code"]',
                            'canvas[aria-label*="Scan QR"]',
                        ]
                        qr_visible = False
                        for selector in qr_selectors:
                            try:
                                qr = page.query_selector(selector)
                                if qr:
                                    qr_visible = True
                                    self.logger.warning("QR code visible - session not logged in!")
                                    self.logger.warning("Please run: python scripts/whatsapp_setup_fixed.py")
                                    break
                            except:
                                continue

                        if qr_visible:
                            self.logger.error("WhatsApp not logged in. Run setup script first.")
                            return items

                    except Exception as e:
                        self.logger.debug(f"QR check error: {e}")

                    # Wait for successful login indicators
                    self.logger.info("Waiting for WhatsApp to load...")

                    # Wait for chat list to appear
                    try:
                        page.wait_for_selector('[data-testid="chat-list"], [role="list"], [role="row"]', timeout=60000)
                        time.sleep(5)  # Extra wait for messages to load
                    except PlaywrightTimeout:
                        self.logger.warning("Timeout waiting for chat list - may need to login")
                        return items

                    # Find all chat rows (current WhatsApp Web structure)
                    all_chats = page.query_selector_all('[role="row"], [role="listitem"]')

                    self.logger.info(f"Found {len(all_chats)} total chats")

                    for chat in all_chats:
                        try:
                            # Get chat text
                            text = chat.inner_text().lower()

                            # Check for urgent keywords
                            if any(kw in text for kw in URGENT_KEYWORDS):
                                # Try to extract sender name from chat text
                                lines = text.split('\n')
                                sender = lines[0] if lines else "Unknown"
                                message = '\n'.join(lines[1:]) if len(lines) > 1 else text

                                # Create unique ID
                                message_id = f"wa_{int(time.time())}_{sender.replace(' ', '_')}"

                                # Skip if already processed
                                if message_id in self.processed_messages:
                                    continue

                                items.append({
                                    'id': message_id,
                                    'data': {
                                        'sender': sender,
                                        'message': message,
                                        'timestamp': datetime.now().isoformat(),
                                        'type': 'whatsapp',
                                        'urgent': True
                                    }
                                })

                        except Exception as e:
                            self.logger.debug(f"Error parsing chat: {e}")
                            continue

                except PlaywrightTimeout:
                    self.logger.warning("Timeout waiting for WhatsApp to load")
                except Exception as e:
                    self.logger.error(f"Error checking WhatsApp: {e}")

                finally:
                    context.close()

        except Exception as e:
            self.logger.error(f"Error in check_for_updates: {e}")

        return items

    def create_action_file(self, item: Dict[str, Any]) -> Path:
        """Create action file for WhatsApp message."""
        item_id = item['id']
        data = item['data']

        sender = data.get('sender', 'Unknown')
        message = data.get('message', '')
        timestamp = data.get('timestamp', datetime.now().isoformat())

        # Create markdown file
        filename = f"WHATSAPP_{item_id}.md"
        filepath = self.needs_action / filename

        content = f"""---
type: whatsapp
from: {sender}
received: {timestamp}
priority: high
status: pending
---

# WhatsApp Message from {sender}

## Message
{message}

## Detected Keywords
{', '.join([kw for kw in URGENT_KEYWORDS if kw in message.lower()])})

## Suggested Actions
- [ ] Reply to {sender}
- [ ] Forward if needed
- [ ] Archive after processing

## Metadata
- Source: WhatsApp Web
- Detected: {timestamp}
- Watcher: WhatsAppWatcher
"""

        filepath.write_text(content, encoding='utf-8')

        # Mark as processed
        self.processed_messages.add(item_id)
        self._save_processed_messages()

        return filepath


# CLI entry point
def main():
    """Run WhatsApp watcher from command line."""
    import argparse

    parser = argparse.ArgumentParser(
        description="WhatsApp Watcher - Monitor for urgent messages"
    )
    parser.add_argument("--once", action="store_true",
                        help="Run once and exit")
    parser.add_argument("--daemon", action="store_true",
                        help="Run continuously as daemon")
    parser.add_argument("--interval", type=int, default=30,
                        help="Check interval in seconds (default: 30)")
    parser.add_argument("--session", type=str,
                        help="Path to WhatsApp session directory")
    parser.add_argument("--vault", type=str,
                        help="Path to vault (default: AI_Employee_Vault)")

    args = parser.parse_args()

    # Create watcher
    watcher = WhatsAppWatcher(
        vault_path=Path(args.vault) if args.vault else VAULT_ROOT,
        check_interval=args.interval,
        session_path=args.session,
        daemon=args.daemon
    )

    if args.once:
        # Run once and exit
        count = watcher.run_once()
        print(f"Processed {count} WhatsApp messages")
        return 0 if count >= 0 else 1
    else:
        # Run continuously
        print(f"Starting WhatsApp Watcher (checking every {args.interval}s)")
        watcher.run()
        return 0


if __name__ == "__main__":
    sys.exit(main())
