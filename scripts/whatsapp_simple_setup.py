#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WhatsApp Manual Setup - Simple QR Code Scanner
====================================
Easy one-time WhatsApp Web session setup
"""

import os
import sys
from pathlib import Path

# Fix Windows encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# Load environment
ENV_FILE = Path(__file__).parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            if line.strip() and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

print("=" * 50)
print("  WHATSAPP SETUP - SIMPLE GUIDE")
print("=" * 50)
print()

PROJECT_ROOT = Path(__file__).parent.parent
WHATSAPP_SESSION_PATH = PROJECT_ROOT / "whatsapp_session"

print("Follow these steps:")
print()

print("STEP 1: Manually Setup WhatsApp (One-time)")
print("-" * 40)
print()
print("1. Open Google Chrome browser")
print("2. Go to: https://web.whatsapp.com")
print("3. Open WhatsApp on your PHONE")
print("4. Tap: Menu (3 dots top right) → Linked Devices")
print("5. Tap: 'Link a Device'")
print("6. Select: 'Link with phone number together'")
print("7. QR code will appear on screen")
print("8. Scan with your phone camera")
print("9. Click 'Link this device' OR 'This device'")
print("10. Wait for WhatsApp Web to load")
print("11. Close browser")
print()

print("STEP 2: Save Session Path")
print("-" * 40)
print()
print(f"Session will be saved to: {WHATSAPP_SESSION_PATH}")
print()
print("This folder will contain:")
print("  - Login cookies")
print("  - Session data")
print("  - Authentication info")
print()

print("STEP 3: Test WhatsApp Integration")
print("-" * 40)
print()
print("Run this command to test:")
print(f"  python scripts/whatsapp_watcher.py --once")
print()

print("STEP 4: Start WhatsApp Watcher (Automatic)")
print("-" * 40)
print()
print("Run this command to start monitoring:")
print(f"  python scripts/whatsapp_watcher.py --daemon")
print()

print("=" * 50)
print("Setup Complete!")
print("=" * 50)
print()
print("NOTE: WhatsApp session works best when:")
print("  - Phone and computer are on same network")
print("  - Phone has internet connection")
print("  - Computer is running")
print()
