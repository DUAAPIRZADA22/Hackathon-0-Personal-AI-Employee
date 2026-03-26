# gmail-send

Send real emails via SMTP with TLS authentication.

---

## Setup

Set environment variables:
```bash
export EMAIL_ADDRESS="your_email@gmail.com"
export EMAIL_PASSWORD="your_app_password"
```

For Gmail, use an App Password: https://myaccount.google.com/apppasswords

---

## Usage

```bash
python .claude/skills/gmail-send/scripts/send_email.py --to recipient@example.com --subject "Hello" --body "Message content"
```

---

## Outputs

- `EMAIL_SENT` - Email delivered successfully
- `ERROR: <reason>` - Delivery failed

---

## Requirements

- SMTP server: smtp.gmail.com:587
- TLS encryption required
- Environment variables must be set before execution
