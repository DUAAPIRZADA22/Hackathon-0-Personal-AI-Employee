#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test Instagram Login"""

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

print("[TEST] Instagram Login Test")
print("=" * 40)

username = os.environ.get("INSTAGRAM_USERNAME")
password = os.environ.get("INSTAGRAM_PASSWORD")

if not username:
    print("[ERROR] INSTAGRAM_USERNAME not set in .env")
    sys.exit(1)

if not password:
    print("[ERROR] INSTAGRAM_PASSWORD not set in .env")
    sys.exit(1)

print(f"[OK] Username: {username}")
print(f"[OK] Password: {'*' * len(password)}")

try:
    from instagrapi import Client

    print("[TEST] Connecting to Instagram...")
    client = Client()

    print("[TEST] Logging in...")
    client.login(username, password)

    print("[SUCCESS] Login successful!")
    print(f"[INFO] Account: {client.user}")
    print(f"[INFO] Followers: {client.user.followers}")
    print(f"[INFO] Following: {client.user.following}")

    client.logout()
    print("[SUCCESS] Test completed!")

except ImportError:
    print("[ERROR] instagrapi not installed")
    print("Run: pip install instagrapi")
    sys.exit(1)

except Exception as e:
    print(f"[ERROR] {e}")
    sys.exit(1)
