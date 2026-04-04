#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test Twitter Automation"""

import os
import sys
from pathlib import Path

# Load environment
ENV_FILE = Path(__file__).parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            if line.strip() and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

print("[TEST] Twitter Automation Test")
print("=" * 40)

username = os.environ.get("TWITTER_USERNAME")
password = os.environ.get("TWITTER_PASSWORD")

if not username:
    print("[ERROR] TWITTER_USERNAME not set in .env")
    sys.exit(1)

if not password:
    print("[ERROR] TWITTER_PASSWORD not set in .env")
    sys.exit(1)

print(f"[OK] Username: {username}")
print(f"[OK] Password: {'*' * len(password)}")

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options

    print("[TEST] Starting Chrome...")
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=chrome_options)

    print("[TEST] Opening Twitter...")
    driver.get("https://twitter.com")

    print("[OK] Browser opened successfully!")
    print("[INFO] Twitter loaded - login test ready")

    time.sleep(3)
    driver.quit()

    print("[SUCCESS] Test completed!")

except ImportError:
    print("[ERROR] Selenium not installed")
    print("Run: pip install selenium")
    sys.exit(1)

except Exception as e:
    print(f"[ERROR] {e}")
    sys.exit(1)
