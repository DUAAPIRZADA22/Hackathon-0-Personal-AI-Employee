#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Browser Automation - Post to LinkedIn for free using Selenium
====================================================================
Features:
- Post text updates to LinkedIn
- No API required
- Works just like a human posting
"""

import os
import sys
import time
import argparse
from datetime import datetime
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Load environment variables
possible_env_paths = [
    Path(__file__).parent.parent / ".env",
    Path.cwd() / ".env",
]

for env_path in possible_env_paths:
    if env_path.exists():
        print(f"[INFO] Loading .env from: {env_path}")
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()
        break

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
SOCIAL_LOG = PROJECT_ROOT / "AI_Employee_Vault" / "Reports" / "Social_Log.md"
SOCIAL_LOG.parent.mkdir(parents=True, exist_ok=True)

LINKEDIN_MAX_LENGTH = 3000


def log_social_post(platform: str, content: str, status: str, url: str = ""):
    """Log social media post to Social_Log.md."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"\n---\nPlatform: {platform}\nDate: {timestamp}\nContent: {content}\nStatus: {status}\n"
    if url:
        log_entry += f"URL: {url}\n"
    log_entry += "---\n"
    with open(SOCIAL_LOG, 'a', encoding='utf-8') as f:
        f.write(log_entry)


def validate_post(content: str) -> tuple[bool, str]:
    """Validate LinkedIn post content."""
    if not content or not content.strip():
        return False, "Post content cannot be empty"
    if len(content) > LINKEDIN_MAX_LENGTH:
        return False, f"Post too long: {len(content)} characters (max {LINKEDIN_MAX_LENGTH})"
    return True, "OK"


def post_to_linkedin(content: str, headless: bool = False) -> dict:
    """Post to LinkedIn using Selenium browser automation."""
    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.common.keys import Keys

        username = os.environ.get("LINKEDIN_EMAIL")
        password = os.environ.get("LINKEDIN_PASSWORD")

        if not username:
            return {"success": False, "error": "LINKEDIN_EMAIL not configured in .env"}
        if not password:
            return {"success": False, "error": "LINKEDIN_PASSWORD not configured in .env"}

        print(f"[BROWSER] Setting up Chrome driver...")

        # Chrome options
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        # Setup driver
        print("[BROWSER] Starting Chrome...")
        try:
            driver = webdriver.Chrome(options=chrome_options)
        except Exception as e:
            print(f"[BROWSER] Chrome error: {e}")
            raise Exception("Could not start Chrome. Make sure Chrome browser is installed.")

        print("[BROWSER] Navigating to LinkedIn...")
        driver.get("https://www.linkedin.com/login")
        time.sleep(3)

        # Login
        print("[BROWSER] Logging in...")
        try:
            # Email
            email_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            email_input.send_keys(username)
            time.sleep(1)

            # Password
            password_input = driver.find_element(By.ID, "password")
            password_input.send_keys(password)
            time.sleep(1)

            # Click login
            login_button = driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            time.sleep(5)

            print("[BROWSER] Login successful!")

        except Exception as e:
            driver.quit()
            return {"success": False, "error": f"Login failed: {str(e)}"}

        # Navigate to home
        print("[BROWSER] Going to LinkedIn home...")
        driver.get("https://www.linkedin.com/feed/")
        time.sleep(3)

        # Find post box
        print("[BROWSER] Looking for post box...")
        try:
            # Try multiple selectors for the post box
            post_box_selectors = [
                "[data-test-id='share-box-first-level-firebird-button']",
                "button[aria-label='Start a post']",
                ".share-box-first-level-firebird-button",
                "#ember"

            post_box = None
            for selector in post_box_selectors:
                try:
                    post_box = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    break
                except:
                    continue

            if not post_box:
                raise Exception("Could not find post box")

            # Click to open post dialog
            print("[BROWSER] Opening post editor...")
            post_box.click()
            time.sleep(3)

            # Find text area
            text_area = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[contenteditable='true'], textarea[name='text']"))
            )

            # Type content
            print(f"[BROWSER] Posting content ({len(content)} characters)...")
            text_area.send_keys(content)
            time.sleep(2)

            # Find and click post button
            print("[BROWSER] Looking for post button...")
            post_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Post') or contains(., 'post')]"))
            )
            post_button.click()
            time.sleep(5)

            print("[SUCCESS] Post published to LinkedIn!")

            log_social_post("LinkedIn", content[:100], "Success")

            time.sleep(3)
            driver.quit()

            return {
                "success": True,
                "message": "Post published successfully to LinkedIn!"
            }

        except Exception as e:
            driver.quit()
            error_msg = f"Error posting: {str(e)}"
            log_social_post("LinkedIn", content[:100], f"Failed: {error_msg}")
            return {"success": False, "error": error_msg}

    except Exception as e:
        error_msg = f"Setup error: {str(e)}"
        log_social_post("LinkedIn", content[:100] if content else "N/A", f"Error: {error_msg}")
        return {"success": False, "error": error_msg}


def main():
    parser = argparse.ArgumentParser(description="LinkedIn Browser Automation")
    parser.add_argument("--content", required=True, help="Post content")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    parser.add_argument("--dry-run", action="store_true", help="Validate without posting")
    args = parser.parse_args()

    content = args.content.strip()

    # Validate
    valid, message = validate_post(content)

    if not valid:
        print(f"[ERROR] {message}")
        return 1

    if args.dry_run:
        print(f"[DRY RUN] Post is valid ({len(content)} characters)")
        print(f"Content:\n{content}")
        return 0

    # Post
    print(f"[LINKEDIN] Starting browser automation...")
    print(f"[LINKEDIN] Content: {content[:100]}...")

    result = post_to_linkedin(content, headless=args.headless)

    if result["success"]:
        print(f"[SUCCESS] {result.get('message')}")
        return 0
    else:
        print(f"[FAILED] {result.get('error')}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
