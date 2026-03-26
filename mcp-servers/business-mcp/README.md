# Business MCP Server

**Gold Tier** - Production-ready MCP server for business operations.

---

## Overview

This MCP server provides the AI Employee with safe, production-grade tools for performing real business operations:

| Tool | Description | Status |
|------|-------------|--------|
| `send_email` | Send emails via Gmail SMTP | ✅ Production Ready |
| `post_linkedin` | Create LinkedIn text posts | ✅ Implemented (LinkedIn may block) |
| `log_activity` | Log business activities | ✅ Production Ready |

---

## Installation

### 1. Install Dependencies

```bash
pip install -r mcp-servers/business-mcp/requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```env
# For email sending
EMAIL_ADDRESS=your-email@gmail.com
EMAIL_PASSWORD=your-app-password

# For LinkedIn (optional - for manual posting workflow)
LINKEDIN_EMAIL=your-linkedin@email.com
LINKEDIN_PASSWORD=your-linkedin-password
```

### 3. Install Playwright Browsers

```bash
playwright install chromium
```

---

## Usage

### Test Mode (Verify Setup)

```bash
python mcp-servers/business-mcp/server.py --test
```

Output:
```
==================================================
Business MCP Server - Test Mode
==================================================

Environment Variables:
  EMAIL_ADDRESS: ✓ Set
  EMAIL_PASSWORD: ✓ Set
  LINKEDIN_EMAIL: ✓ Set
  LINKEDIN_PASSWORD: ✓ Set

Log Directory: AI_Employee_Vault/Logs
Business Log: AI_Employee_Vault/Logs/business.log

Available Tools:
  1. send_email(to, subject, body)
  2. post_linkedin(content)
  3. log_activity(message)
==================================================
```

### Running as MCP Server

The server runs via stdio and can be integrated with any MCP-compatible client:

```bash
python mcp-servers/business-mcp/server.py
```

---

## MCP Client Configuration

### Claude Desktop Configuration

Add to your Claude Desktop `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "business": {
      "command": "python",
      "args": [
        "mcp-servers/business-mcp/server.py"
      ],
      "cwd": "C:\\Users\\3TEE\\OneDrive\\Desktop\\hackathon-0\\bronze-tier",
      "env": {
        "EMAIL_ADDRESS": "your-email@gmail.com",
        "EMAIL_PASSWORD": "your-app-password",
        "LINKEDIN_EMAIL": "your-linkedin@email.com",
        "LINKEDIN_PASSWORD": "your-linkedin-password"
      }
    }
  }
}
```

### Using with Other MCP Clients

Any MCP-compatible client can connect to this server using stdio transport.

---

## Tools Reference

### 1. send_email

Send an email via Gmail SMTP with TLS authentication.

**Parameters:**
- `to` (string, required): Recipient email address
- `subject` (string, required): Email subject line
- `body` (string, required): Email body content (plain text)

**Example:**
```json
{
  "tool": "send_email",
  "arguments": {
    "to": "client@example.com",
    "subject": "Welcome!",
    "body": "Thank you for joining us!"
  }
}
```

**Response:**
```json
{
  "success": true,
  "to": "client@example.com",
  "subject": "Welcome!",
  "timestamp": "2026-02-25 00:30:00"
}
```

---

### 2. post_linkedin

Create a LinkedIn text post using Playwright browser automation.

**Note:** LinkedIn may block automated browsers. For production use, consider the LinkedIn API or the content generator for manual posting.

**Parameters:**
- `content` (string, required): Post content (text only)

**Example:**
```json
{
  "tool": "post_linkedin",
  "arguments": {
    "content": "Excited to share our AI Employee project! 🤖 #AI #Automation"
  }
}
```

**Response:**
```json
{
  "success": true,
  "content": "...",
  "timestamp": "2026-02-25 00:30:00"
}
```

---

### 3. log_activity

Log a business activity message to the business log file.

**Parameters:**
- `message` (string, required): Activity message to log

**Example:**
```json
{
  "tool": "log_activity",
  "arguments": {
    "message": "Email campaign sent to 100 clients"
  }
}
```

**Response:**
```json
{
  "success": true,
  "timestamp": "2026-02-25 00:30:00",
  "message": "Email campaign sent to 100 clients",
  "log_file": "AI_Employee_Vault/Logs/business.log"
}
```

---

## Logging

All business operations are logged to:

```
AI_Employee_Vault/Logs/business.log
```

Format:
```
2026-02-25 00:30:00 | INFO | Activity logged: Email campaign sent
2026-02-25 00:30:15 | INFO | Email sent to client@example.com
2026-02-25 00:31:00 | INFO | LinkedIn post published successfully
```

---

## Security & Best Practices

1. **Environment Variables:** Never commit `.env` file
2. **App Passwords:** Use Gmail App Passwords, not regular passwords
3. **Rate Limiting:** Be mindful of email and API rate limits
4. **Logging:** All actions are logged for audit trails
5. **Error Handling:** Graceful degradation if services are unavailable

---

## Troubleshooting

### Email Authentication Failed

```
ERROR: Authentication failed - check EMAIL_ADDRESS and EMAIL_PASSWORD
```

**Solution:** Generate a new Gmail App Password from https://myaccount.google.com/apppasswords

### LinkedIn Timeout

```
ERROR: Page.goto: Timeout exceeded
```

**Solution:** LinkedIn blocks automation. Use:
- LinkedIn API (requires developer account)
- Content generator + manual posting
- Third-party tools (Buffer, Hootsuite)

### MCP Server Not Starting

**Solution:**
1. Check Python version (3.10+ required)
2. Install dependencies: `pip install -r requirements.txt`
3. Verify environment variables are set
4. Run test mode: `python server.py --test`

---

## Production Deployment

For production use:

1. **Use environment variables** for all credentials
2. **Enable error logging** to file
3. **Set up monitoring** for business.log
4. **Implement rate limiting** for email sending
5. **Consider LinkedIn API** instead of Playwright
6. **Regular backups** of log files

---

## Gold Tier Completion

This MCP server completes the **Gold Tier** requirements:

✅ Production-ready Python implementation
✅ Real business actions (email, LinkedIn, logging)
✅ MCP-compatible protocol
✅ Environment variable configuration
✅ Comprehensive error handling
✅ Activity logging
✅ Full documentation

---

**Status:** Production Ready ✅
**Tier:** Gold
**Version:** 1.0.0
