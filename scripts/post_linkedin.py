#!/usr/bin/env python3
"""
LinkedIn Post - Publish text posts using Playwright browser automation.

Platinum Tier Features:
- DRY_RUN mode for testing
- Rate limiting (max 5/hour)
- Audit logging
"""

import os
import sys
import argparse
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

# Load environment variables
ENV_FILE = Path(__file__).parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Add security module
sys.path.insert(0, str(Path(__file__).parent))
try:
    from security import is_dry_run, log_dry_run, rate_limit_check, log_action
except ImportError:
    def is_dry_run(): return os.environ.get("DRY_RUN", "false").lower() == "true"
    def log_dry_run(action, details): print(f"[DRY RUN] {action}: {details}")
    def rate_limit_check(action): return (True, "OK")
    def log_action(*args, **kwargs): pass


def post_to_linkedin(content):
    """Publish a text post to LinkedIn using Playwright."""
    email = os.environ.get("LINKEDIN_EMAIL")
    password = os.environ.get("LINKEDIN_PASSWORD")

    if not email or not password:
        print("ERROR: LINKEDIN_EMAIL and LINKEDIN_PASSWORD environment variables required")
        sys.exit(1)

    # Check DRY_RUN mode
    if is_dry_run():
        log_dry_run("linkedin_post", {
            "content": content[:100] + "..." if len(content) > 100 else content,
            "length": len(content)
        })
        log_action("linkedin", "feed_post", {"content_length": len(content)}, result="dry_run")
        print("DRY_RUN: Would post to LinkedIn")
        sys.exit(0)

    # Check rate limit
    allowed, message = rate_limit_check("linkedin")
    if not allowed:
        print(f"RATE_LIMIT: {message}")
        log_action("linkedin", "feed_post", {"content_length": len(content)}, result="rate_limited")
        sys.exit(1)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=1000)
            context = browser.new_context()
            page = context.new_page()

            print("Navigating to LinkedIn...")
            # Navigate to LinkedIn login
            page.goto("https://www.linkedin.com/login", timeout=60000)

            # Login
            page.fill('input[name="session_key"]', email)
            page.fill('input[name="session_password"]', password)
            page.click('button[type="submit"]')

            # Wait for navigation after login
            page.wait_for_load_state("networkidle", timeout=15000)

            # Check if login succeeded
            if page.url.startswith("https://www.linkedin.com/checkpoint/"):
                print("ERROR: Additional verification required - please login manually once")
                browser.close()
                sys.exit(1)

            # Navigate to home/feed
            page.goto("https://www.linkedin.com/feed/")
            page.wait_for_load_state("networkidle", timeout=15000)

            # Click post creation button
            try:
                page.click('button[aria*="Start a post"]', timeout=10000)
                page.click('button[aria*="Start a post"]', timeout=10000)
            except:
                # Try alternative selector
                page.click('#ember39', timeout=10000)

            # Wait for post modal
            time.sleep(2)

            # Find and fill the post content box
            content_box = page.locator('div[contenteditable="true"]').first
            content_box.fill(content)
            time.sleep(1)

            # Click post button
            post_button = page.locator('button:has-text("Post")').last
            post_button.click()

            # Wait for post to complete
            page.wait_for_load_state("networkidle", timeout=10000)
            time.sleep(2)

            browser.close()
            print("POST_SUCCESS")
            log_action("linkedin", "feed_post", {"content_length": len(content)}, result="success")
            sys.exit(0)

    except Exception as e:
        print(f"ERROR: {e}")
        log_action("linkedin", "feed_post", {"content_length": len(content)}, result=f"error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Post to LinkedIn")
    parser.add_argument("--content", required=True, help="Post content")
    args = parser.parse_args()

    post_to_linkedin(args.content)
