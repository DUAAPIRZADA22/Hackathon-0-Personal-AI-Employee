#!/usr/bin/env python3
"""
Test Facebook API posting
Tests if your Facebook credentials work and can post to your page.
"""

import os
import sys
import requests
from pathlib import Path

# Load environment variables
ENV_FILE = Path(__file__).parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Get Facebook credentials
PAGE_ID = os.environ.get("FACEBOOK_PAGE_ID")
ACCESS_TOKEN = os.environ.get("FACEBOOK_ACCESS_TOKEN")
APP_ID = os.environ.get("FACEBOOK_APP_ID")

print("=" * 60)
print("Facebook API Test")
print("=" * 60)
print()

# Check credentials
print("[1] Checking credentials...")
if not PAGE_ID:
    print("  [ERROR] FACEBOOK_PAGE_ID not found in .env")
    sys.exit(1)
if not ACCESS_TOKEN:
    print("  [ERROR] FACEBOOK_ACCESS_TOKEN not found in .env")
    sys.exit(1)
if not APP_ID:
    print("  [ERROR] FACEBOOK_APP_ID not found in .env")
    sys.exit(1)

print(f"  [OK] App ID: {APP_ID}")
print(f"  [OK] Page ID: {PAGE_ID}")
print(f"  [OK] Access Token: {ACCESS_TOKEN[:20]}...")
print()

# Test 1: Get Page Info
print("[2] Testing page access...")
try:
    url = f"https://graph.facebook.com/v19.0/{PAGE_ID}"
    params = {
        "fields": "name,id",
        "access_token": ACCESS_TOKEN
    }
    response = requests.get(url, params=params)
    data = response.json()

    if response.status_code == 200 and "name" in data:
        print(f"  [OK] Connected to page: {data['name']}")
        print(f"  [OK] Page ID: {data['id']}")
    else:
        print(f"  [ERROR] Error: {data}")
        print(f"  Status code: {response.status_code}")
        sys.exit(1)
except Exception as e:
    print(f"  [ERROR] Exception: {e}")
    sys.exit(1)

print()

# Test 2: Create a Test Post
print("[3] Creating test post...")
test_message = "AI Employee Test Post\n\nThis is an automated test post from my AI Employee system. If you see this, Facebook API is working! #Automation #AI"

try:
    url = f"https://graph.facebook.com/v19.0/{PAGE_ID}/feed"
    params = {
        "message": test_message,
        "access_token": ACCESS_TOKEN
    }
    response = requests.post(url, params=params)
    data = response.json()

    if response.status_code == 200 and "id" in data:
        post_id = data["id"]
        print(f"  [OK] Post created successfully!")
        print(f"  [OK] Post ID: {post_id}")
        print()
        print(f"  View your post at:")
        print(f"  https://www.facebook.com/{PAGE_ID}/posts/{post_id.split('_')[1]}")
    else:
        print(f"  [ERROR] Error creating post")
        print(f"  Response: {data}")
        print(f"  Status code: {response.status_code}")

        # Check for common errors
        if "error" in data:
            error = data["error"]
            print(f"  Error message: {error.get('message', 'Unknown')}")
            error_code = error.get('code', 0)

            if error_code == 190:
                print("  [WARNING] Access token is invalid or expired")
                print("  → Regenerate your access token")
            elif error_code == 200:
                print("  [WARNING] Permissions error")
                print("  → Your app needs additional permissions")
            elif error_code == 368:
                print("  [WARNING] Action temporarily blocked")
                print("  → Wait a few minutes and try again")

        sys.exit(1)

except Exception as e:
    print(f"  [ERROR] Exception: {e}")
    sys.exit(1)

print()
print("=" * 60)
print("[OK] Facebook API test completed successfully!")
print("=" * 60)
