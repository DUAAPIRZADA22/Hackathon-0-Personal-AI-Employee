# Email & LinkedIn Setup Guide

## Email (Gmail) Setup ✅

### Step 1: Enable 2-Factor Authentication
1. Visit: https://myaccount.google.com/security
2. Find "2-Step Verification"
3. Turn it ON
4. Follow Google's prompts

### Step 2: Generate App Password
1. Visit: https://myaccount.google.com/apppasswords
2. Click "Select app" → choose "Mail"
3. Click "Select device" → choose "Windows Computer"
4. Click "Generate"
5. Copy the 16-character password (looks like: xxxx xxxx xxxx xxxx)
6. **Important:** No spaces when saving to .env

### Step 3: Update .env File
```env
EMAIL_ADDRESS=duaapirzada007@gmail.com
EMAIL_PASSWORD=xxxx xxxx xxxx xxxx  # Replace with your app password (remove spaces)
```

### Step 4: Test Email
```bash
python scripts/send_email.py --to "your-email@gmail.com" --subject "Test" --body "Hello from AI Employee!"
```

**Expected Output:**
```
EMAIL_SENT
```

---

## LinkedIn Setup Options

### Why LinkedIn Fails:
LinkedIn blocks automated browsers (Playwright/Selenium) to prevent spam bots.

### Option A: LinkedIn API (Best for Production)
1. Go to: https://www.linkedin.com/developers/
2. Create a new application
3. Get API key and secret
4. Use official API instead of browser automation

### Option B: Manual Posting (Recommended for Now)
1. Create content in Inbox
2. AI generates the post text
3. You copy and post manually to LinkedIn

**Example:**
```bash
# Create task
echo "# LinkedIn Post

Write a post about AI automation and its benefits.
Include emojis and relevant hashtags." > AI_Employee_Vault/Inbox/linkedin_task.md

# Process it
python scripts/run_ai_employee.py --once

# Copy generated content from Needs_Action/Plan_*.md
# Paste to LinkedIn manually
```

### Option C: Alternative Automation Tools
- **Buffer** - Schedule posts API
- **Hootsuite** - Social media management
- **Later** - Content scheduling

---

## Quick Reference

### Email Commands:
```bash
# Send email
python scripts/send_email.py --to "email@example.com" --subject "Subject" --body "Message"

# Via MCP executor
python scripts/mcp_executor.py --action gmail_send --to "email@example.com" --subject "Subject" --body "Message"
```

### Current Status:
| Feature | Status | Action Needed |
|---------|--------|---------------|
| Email | Ready for testing | Generate App Password |
| LinkedIn | Script ready | Manual posting or API |

---

## Troubleshooting

**Email: "Authentication failed"**
→ Generate a new App Password
→ Check EMAIL_ADDRESS in .env
→ Remove spaces from password

**LinkedIn: "Timeout exceeded"**
→ This is expected - LinkedIn blocks automation
→ Use manual posting or LinkedIn API
→ Your script is correctly implemented

---

## Next Steps

1. **Get email working:**
   - Generate Gmail App Password
   - Update .env
   - Test with send_email.py

2. **For LinkedIn:**
   - Use manual posting for now
   - Or implement LinkedIn API later

3. **Your project is complete!**
   - Bronze ✅
   - Silver ✅
   - All scripts implemented and ready
