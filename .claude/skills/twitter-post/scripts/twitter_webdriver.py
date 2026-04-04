#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Twitter Automation - Uses system ChromeDriver (no download required)
====================================================================
This script uses your installed Chrome browser without downloading drivers.
"""

import os
import sys
import time
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Load environment variables
possible_env_paths = [
    Path(__file__).parent.parent.parent / ".env",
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

def post_tweet_simple(content: str):
    """Post tweet using simple browser automation."""
    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service

        username = os.environ.get("TWITTER_USERNAME")
        password = os.environ.get("TWITTER_PASSWORD")

        if not username:
            return {"success": False, "error": "TWITTER_USERNAME not set"}
        if not password:
            return {"success": False, "error": "TWITTER_PASSWORD not set"}

        print(f"[INFO] Username: {username}")

        # Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")

        # Disable automated build info
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        # Try to use system ChromeDriver
        print("[INFO] Starting Chrome browser...")

        # First try without specifying driver (let Selenium find it)
        try:
            driver = webdriver.Chrome(options=chrome_options)
        except Exception as e:
            # If that fails, try common ChromeDriver locations
            import shutil
            chromedriver_path = shutil.which("chromedriver")
            if chromedriver_path:
                service = Service(chromedriver_path)
                driver = webdriver.Chrome(service=service, options=chrome_options)
            else:
                raise Exception("ChromeDriver not found. Please install ChromeDriver or add it to PATH.")

        print("[INFO] Opening Twitter...")
        driver.get("https://twitter.com")
        time.sleep(5)

        # Check if already logged in
        try:
            tweet_box = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="tweetTextarea_0"]'))
            )
            print("[INFO] Already logged in!")
        except:
            print("[INFO] Logging in...")
            # Find and click login
            try:
                login_link = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Log in')]"))
                )
                login_link.click()
                time.sleep(2)
            except:
                # Try alternative login button
                login_link = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, 'a[href="/login"]'))
                )
                login_link.click()
                time.sleep(2)

            # Enter username
            username_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[autocomplete="username"]'))
            )
            username_input.send_keys(username)
            time.sleep(1)

            # Click Next
            next_button = driver.find_element(By.XPATH, "//span[contains(text(), 'Next')]")
            next_button.click()
            time.sleep(2)

            # Enter password
            password_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[name="password"]'))
            )
            password_input.send_keys(password)
            time.sleep(1)

            # Click Log in
            login_button = driver.find_element(By.XPATH, "//span[contains(text(), 'Log in')]")
            login_button.click()
            time.sleep(5)

            print("[INFO] Login successful!")

        # Post tweet
        print(f"[INFO] Posting tweet: {content}")

        tweet_box = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="tweetTextarea_0"]'))
        )

        driver.execute_script("arguments[0].click();", tweet_box)
        time.sleep(1)

        tweet_box.send_keys(content)
        time.sleep(2)

        post_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="tweetButtonInline"]'))
        )
        post_button.click()
        time.sleep(5)

        print("[SUCCESS] Tweet posted!")

        time.sleep(3)
        driver.quit()

        return {"success": True, "message": "Tweet posted successfully!"}

    except Exception as e:
        error_msg = f"Error: {str(e)}"
        print(f"[ERROR] {error_msg}")
        return {"success": False, "error": error_msg}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python twitter_webdriver.py \"Your tweet here\"")
        sys.exit(1)

    tweet_content = sys.argv[1]
    print(f"[INFO] Tweet content: {tweet_content}")

    result = post_tweet_simple(tweet_content)

    if result["success"]:
        print(f"[SUCCESS] {result.get('message')}")
        sys.exit(0)
    else:
        print(f"[FAILED] {result.get('error')}")
        sys.exit(1)
