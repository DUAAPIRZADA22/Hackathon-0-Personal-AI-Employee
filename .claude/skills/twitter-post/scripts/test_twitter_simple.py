#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Simple Twitter automation test"""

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
    Path(__file__).parent.parent.parent / ".env",  # From skill location
    Path.cwd() / ".env",  # From current working directory
    Path(__file__).parent.parent.parent.parent / ".env",  # One level up
]

ENV_FILE = None
for path in possible_env_paths:
    if path.exists():
        ENV_FILE = path
        break

if ENV_FILE:
    print(f"[INFO] Loading .env from: {ENV_FILE}")
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()
else:
    print("[WARNING] .env file not found in any location")

# Get credentials
username = os.environ.get("TWITTER_USERNAME")
password = os.environ.get("TWITTER_PASSWORD")

print(f"Username: {username}")
print(f"Password: {'*' * len(password) if password else 'Not set'}")

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options

    print("[TEST] Creating Chrome driver...")

    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=chrome_options)

    print("[TEST] Opening Twitter...")
    driver.get("https://twitter.com")
    time.sleep(5)

    print("[TEST] Browser opened successfully!")
    print("[TEST] Keeping browser open for 10 seconds...")
    time.sleep(10)

    print("[TEST] Closing browser...")
    driver.quit()

    print("[TEST] Test completed successfully!")

except Exception as e:
    print(f"[ERROR] {e}")
    import traceback
    traceback.print_exc()
