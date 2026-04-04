# WhatsApp Integration - Quick Setup Guide

## Fixed Issues
- ✅ Browser now stays open for **45 minutes** for QR scanning
- ✅ Session properly saves to prevent re-login
- ✅ Fixed profile user error with proper authentication
- ✅ Better error handling and status checks

---

## Step 1: Initial Setup (One-time)

Run the fixed setup script:

```bash
python scripts/whatsapp_setup_fixed.py
```

**What this does:**
1. Opens Chrome browser with WhatsApp Web
2. Keeps it open for **45 minutes** (you can close early if done)
3. Waits for you to scan QR code with your phone
4. Automatically saves session when logged in
5. Creates persistent session directory

**To scan QR code:**
1. Open WhatsApp on your phone
2. Tap: Menu (3 dots) → Linked Devices
3. Tap: "Link a Device"
4. Scan the QR code on computer screen
5. Wait for WhatsApp Web to load

---

## Step 2: Test the Session

After setup, test if session works:

```bash
python scripts/whatsapp_test_fixed.py
```

**Expected output:**
```
SUCCESS: LOGGED IN!
  Found: chat-list
  Chats found: 25
```

**If you see QR code again:**
```bash
# Run setup again and scan fresh
python scripts/whatsapp_setup_fixed.py
```

---

## Step 3: Run WhatsApp Watcher

### Test Once:
```bash
python scripts/whatsapp_watcher.py --once
```

### Run Continuously (Daemon):
```bash
python scripts/whatsapp_watcher.py --daemon
```

### With Custom Interval:
```bash
python scripts/whatsapp_watcher.py --daemon --interval 60
```

---

## Session Location

Session is saved to: `whatsapp_session/`

This folder contains:
- Login cookies
- Authentication tokens
- Local storage data
- Browser profile

**Do NOT delete this folder** if you want to stay logged in!

---

## Troubleshooting

### QR code appears every time?

**Cause:** Session not saving properly

**Fix:**
```bash
# Delete old session and start fresh
rm -rf whatsapp_session
python scripts/whatsapp_setup_fixed.py
```

### Profile user error?

**Cause:** Authentication token expired or corrupted

**Fix:**
```bash
# Run setup again to refresh session
python scripts/whatsapp_setup_fixed.py
```

### Browser closes too quickly?

**Fixed:** New setup keeps browser open for 45 minutes

### Can't scan QR code in time?

**Solution:** The fixed version waits 45 minutes automatically

---

## How It Works

```
┌─────────────────────────────────────────────────────┐
│  WhatsApp Setup Script                              │
│  (whatsapp_setup_fixed.py)                          │
├─────────────────────────────────────────────────────┤
│  1. Creates: whatsapp_session/                      │
│  2. Opens Chrome with WhatsApp Web                  │
│  3. Waits up to 45 minutes for QR scan              │
│  4. Detects successful login                        │
│  5. Saves cookies + session data                    │
│  6. Closes browser                                  │
└─────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│  Session Saved                                      │
│  Location: whatsapp_session/Default/                │
│  - Cookies (authentication)                         │
│  - Local Storage (session data)                     │
│  - Preferences (settings)                           │
└─────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│  WhatsApp Watcher                                   │
│  (whatsapp_watcher.py)                              │
├─────────────────────────────────────────────────────┤
│  1. Loads saved session                             │
│  2. Opens WhatsApp Web (already logged in)          │
│  3. Monitors for urgent messages                    │
│  4. Creates action files in Needs_Action/           │
└─────────────────────────────────────────────────────┘
```

---

## Environment Variables (Optional)

Add to `.env`:

```bash
# WhatsApp Business API (for sending messages - optional)
WHATSAPP_PHONE_NUMBER_ID=your_phone_id
WHATSAPP_ACCESS_TOKEN=your_access_token

# WhatsApp Web Session Path (auto-detected)
WHATSAPP_SESSION_PATH=./whatsapp_session
```

---

## Features

| Feature | Description |
|---------|-------------|
| **Persistent Session** | Stay logged in across restarts |
| **Auto-reconnect** | Handles temporary disconnects |
| **Keyword Detection** | Finds urgent messages automatically |
| **Action Files** | Creates tasks for detected messages |
| **Daemon Mode** | Runs 24/7 monitoring |
| **Custom Interval** | Check every N seconds |

---

## Detected Keywords

Messages containing these words trigger alerts:
- urgent
- asap
- invoice
- payment
- help
- important
- emergency
- deadline
- problem

---

## File Structure

```
whatsapp_session/               # DO NOT DELETE
└── Default/
    ├── Cookies                 # Authentication
    ├── Local Storage/          # Session data
    └── Preferences             # Settings

logs/
├── whatsappwatcher.log         # Watcher logs
└── whatsapp_session_status.json # Session status

AI_Employee_Vault/Needs_Action/
└── WHATSAPP_*.md              # Detected messages
```

---

## Platinum Tier Integration

Once WhatsApp is working, it integrates with:
- ✅ File System Watcher (auto-process messages)
- ✅ Ralph Chaining (auto-reply to urgent)
- ✅ CEO Briefing (summarize WhatsApp activity)
- ✅ Audit Logging (track all actions)
- ✅ Dashboard (show WhatsApp status)

---

## Need Help?

1. Check logs: `type logs\whatsappwatcher.log`
2. Test session: `python scripts/whatsapp_test_fixed.py`
3. Re-run setup: `python scripts/whatsapp_setup_fixed.py`

---

**WhatsApp Platinum Tier Integration Complete!** 🚀
