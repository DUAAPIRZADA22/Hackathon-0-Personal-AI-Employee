# linkedin-post

Publish real LinkedIn text posts using browser automation.

---

## Setup

1. Install Playwright:
```bash
pip install playwright
playwright install chromium
```

2. Set environment variables:
```bash
export LINKEDIN_EMAIL="your_email@example.com"
export LINKEDIN_PASSWORD="your_password"
```

---

## Usage

```bash
python .claude/skills/linkedin-post/scripts/post_linkedin.py --content "Your post content here"
```

---

## Outputs

- `POST_SUCCESS` - Post published successfully
- `ERROR: <reason>` - Posting failed

---

## Requirements

- Chromium browser via Playwright
- Valid LinkedIn credentials
- Active internet connection
- Headless mode enabled
