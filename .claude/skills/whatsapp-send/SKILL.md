# WhatsApp Send Skill

Send WhatsApp messages via WhatsApp Business API.

## Usage

```bash
# Send a message
python scripts/whatsapp_send.py --to "1234567890" --message "Hello from AI Employee"

# Dry run (test without sending)
python scripts/whatsapp_send.py --to "1234567890" --message "Test" --dry-run

# Check status
python scripts/whatsapp_send.py --status
```

## Setup

1. Get WhatsApp Business API credentials:
   - Go to https://developers.facebook.com/apps
   - Create app → Add WhatsApp product
   - Get Phone Number ID and Access Token

2. Add to `.env`:
```bash
WHATSAPP_PHONE_NUMBER_ID=your_phone_id
WHATSAPP_ACCESS_TOKEN=your_access_token
```

## Features

- Send text messages
- Get message status
- Activity logging to `AI_Employee_Vault/Logs/whatsapp.log`
