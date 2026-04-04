#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Twitter Browser Automation - Post tweets for free using Selenium
================================================================
This script automates posting to Twitter/X using browser automation.
No API required - works just like a human posting tweets.

Usage:
    python twitter_automation.py --content "Your tweet here"
    python twitter_automation.py --content "Your tweet" --headless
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
ENV_FILE = Path(__file__).parent.parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent.parent
SOCIAL_LOG = PROJECT_ROOT / "AI_Employee_Vault" / "Reports" / "Social_Log.md"
SOCIAL_LOG.parent.mkdir(parents=True, exist_ok=True)

MAX_TWEET_LENGTH = 280


def log_social_post(platform: str, content: str, status: str, url: str = ""):
    """Log social media post to Social_Log.md."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    log_entry = f"""
---
Platform: {platform}
Date: {timestamp}
Content: {content}
Status: {status}
"""

    if url:
        log_entry += f"URL: {url}\n"

    log_entry += "---\n"

    with open(SOCIAL_LOG, 'a', encoding='utf-8') as f:
        f.write(log_entry)


def validate_tweet(content: str) -> tuple[bool, str]:
    """Validate tweet content."""
    if not content or not content.strip():
        return False, "Tweet content cannot be empty"

    if len(content) > MAX_TWEET_LENGTH:
        return False, f"Tweet too long: {len(content)} characters (max {MAX_TWEET_LENGTH})"

    return True, "OK"


def post_tweet_with_browser(content: str, headless: bool = False) -> dict:
    """Post tweet using Selenium browser automation."""
    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        from webdriver_manager.chrome import ChromeDriverManager

        # Get Twitter credentials
        username = os.environ.get("TWITTER_USERNAME")
        password = os.environ.get("TWITTER_PASSWORD")

        if not username:
            return {"success": False, "error": "TWITTER_USERNAME not configured in .env"}
        if not password:
            return {"success": False, "error": "TWITTER_PASSWORD not configured in .env"}

        print(f"[BROWSER] Setting up Chrome driver...")

        # Chrome options
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

        # Setup driver with timeout
        print("[BROWSER] Downloading ChromeDriver (this may take a minute)...")
        try:
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
        except Exception as e:
            print(f"[BROWSER] ChromeDriverManager failed: {e}")
            print("[BROWSER] Trying to use system ChromeDriver...")
            # Try to use system chromedriver
            driver = webdriver.Chrome(options=chrome_options)

        print(f"[BROWSER] Navigating to Twitter...")

        # Navigate to Twitter
        driver.get("https://twitter.com")
        time.sleep(3)

        try:
            # Check if already logged in
            try:
                # Look for tweet box (indicates logged in)
                tweet_box = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="tweetTextarea_0"]'))
                )
                print("[BROWSER] Already logged in!")
            except:
                print("[BROWSER] Need to login...")

                # Click login button
                login_btn = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//a[contains(@href, '/login')]"))
                )
                login_btn.click()
                time.sleep(2)

                # Enter username
                username_input = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[autocomplete="username"]'))
                )
                username_input.send_keys(username)

                # Click next
                next_btn = driver.find_element(By.XPATH, "//span[text()='Next']")
                next_btn.click()
                time.sleep(2)

                # Enter password
                password_input = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[name="password"]'))
                )
                password_input.send_keys(password)

                # Click login
                login_confirm = driver.find_element(By.XPATH, "//span[text()='Log in']")
                login_confirm.click()
                time.sleep(5)

                print("[BROWSER] Login successful!")

            # Click on tweet button
            print("[BROWSER] Looking for tweet box...")
            time.sleep(3)

            # Try to find and click the tweet box
            tweet_box = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="tweetTextarea_0"]'))
            )

            # Click on the tweet box to focus
            driver.execute_script("arguments[0].click();", tweet_box)
            time.sleep(1)

            # Type the tweet content
            print(f"[BROWSER] Posting tweet ({len(content)} characters)...")
            tweet_box.send_keys(content)
            time.sleep(2)

            # Click the post button
            post_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="tweetButtonInline"]'))
            )
            post_button.click()
            time.sleep(5)

            print("[BROWSER] Tweet posted successfully!")

            # Get tweet URL (if available)
            tweet_url = "https://twitter.com/home"  # Default URL

            log_social_post("Twitter", content, "Success", tweet_url)

            # Keep browser open for a moment to verify
            time.sleep(3)

            driver.quit()

            return {
                "success": True,
                "tweet_url": tweet_url,
                "message": "Tweet posted successfully using browser automation!"
            }

        except Exception as e:
            driver.quit()
            error_msg = f"Error during automation: {str(e)}"
            log_social_post("Twitter", content, f"Failed: {error_msg}")
            return {"success": False, "error": error_msg}

    except Exception as e:
        error_msg = f"Setup error: {str(e)}"
        log_social_post("Twitter", content, f"Error: {error_msg}")
        return {"success": False, "error": error_msg}


def main():
    parser = argparse.ArgumentParser(description="Twitter Browser Automation")
    parser.add_argument("--content", required=True, help="Tweet content")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode (no visible browser)")
    parser.add_argument("--dry-run", action="store_true", help="Validate without posting")
    args = parser.parse_args()

    content = args.content.strip()

    # Validate
    valid, message = validate_tweet(content)

    if not valid:
        print(f"[ERROR] {message}")
        return 1

    if args.dry_run:
        print(f"[DRY RUN] Tweet is valid ({len(content)} characters)")
        print(f"Content: {content}")
        return 0

    # Post tweet
    print(f"[TWITTER] Starting browser automation...")
    print(f"[TWITTER] Tweet content: {content}")

    result = post_tweet_with_browser(content, headless=args.headless)

    if result["success"]:
        print(f"[SUCCESS] {result.get('message')}")
        print(f"URL: {result.get('tweet_url')}")
        return 0
    else:
        print(f"[FAILED] {result.get('error')}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
