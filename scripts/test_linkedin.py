#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test LinkedIn Login"""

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

print("[TEST] LinkedIn Automation Test")
print("=" * 40)

email = os.environ.get("LINKEDIN_EMAIL")
password = os.environ.get("LINKEDIN_PASSWORD")

if not email:
    print("[ERROR] LINKEDIN_EMAIL not set in .env")
    print("[INFO] Current LinkedIn settings in .env:")
    print("LINKEDIN_EMAIL=your-linkedin-email")
    print("LINKEDIN_PASSWORD=your-linkedin-password")
    sys.exit(1)

if not password:
    print("[ERROR] LINKEDIN_PASSWORD not set in .env")
    sys.exit(1)

print(f"[OK] LinkedIn Email: {email}")
print(f"[OK] Password: {'*' * len(password)}")

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options

    print("[TEST] Starting Chrome...")
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=chrome_options)

    print("[TEST] Opening LinkedIn...")
    driver.get("https://www.linkedin.com/login")

    print("[OK] Browser opened successfully!")
    print("[INFO] LinkedIn login page loaded")
    print("[INFO] Ready to post!")

    time.sleep(5)
    driver.quit()

    print("[SUCCESS] Test completed!")

except ImportError:
    print("[ERROR] Selenium not installed")
    print("Run: pip install selenium")
    sys.exit(1)

except Exception as e:
    print(f"[ERROR] {e}")
    sys.exit(1)
