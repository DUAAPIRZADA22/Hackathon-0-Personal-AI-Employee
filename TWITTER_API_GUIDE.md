# Twitter/X API Setup Guide for AI Employee

## Step 1: Get Twitter Developer Access

### 1. Create Twitter Developer Account

1. Go to: https://developer.twitter.com/en/portal/dashboard
2. Sign in with your Twitter/X account
3. Click "Create Project" or "Add App"
4. Choose **Free** tier (sufficient for basic posting)

### 2. Create a New App

1. App Name: `AI_Employee_Bot` (or your choice)
2. Description: `Automated posting for AI Employee system`
3. Website: `http://localhost` (or your actual site)

### 3. Get Your Credentials

After creating the app, you'll get:
- **API Key** (Consumer Key)
- **API Secret** (Consumer Secret)
- **Bearer Token** (for read-only access)

### 4. Generate Access Tokens (For Posting)

To post tweets, you need **OAuth 1.0a** access:

1. Go to your app's **Keys and Tokens** tab
2. Click **Generate** next to "Access Token and Secret"
3. You'll get:
   - **Access Token** (OAuth 1.0a)
   - **Access Token Secret**

### 5. Set App Permissions

1. Go to **Settings** tab of your app
2. Set **App permissions** to: **Read and Write**
3. Save changes
4. **Regenerate** Access Token and Secret after changing permissions

---

## Step 2: Add Credentials to .env

Add these lines to your `.env` file:

```bash
# Twitter/X API Credentials
TWITTER_API_KEY=your_api_key_here
TWITTER_API_SECRET=your_api_secret_here
TWITTER_BEARER_TOKEN=your_bearer_token_here
TWITTER_ACCESS_TOKEN=your_access_token_here
TWITTER_ACCESS_SECRET=your_access_token_secret_here
```

**Example:**
```bash
TWITTER_API_KEY=AbCdEf123456789XyZ
TWITTER_API_SECRET=AbCdEf123456789XyZAbCdEf123456789XyZ
TWITTER_BEARER_TOKEN=AAAAAAAAAAAAAAAAAAAAAAA...
TWITTER_ACCESS_TOKEN=123456789-AbCdEf123456789XyZ
TWITTER_ACCESS_SECRET=AbCdEf123456789XyZAbCdEf123456789XyZ
```

---

## Step 3: Install Twitter Python Library

```bash
pip install tweepy
```

---

## Step 4: Test Twitter Connection

Create a test script:

```bash
python scripts/twitter_test.py
```

Or run this command:

```bash
python mcp-servers/twitter-mcp/server.py --test
```

---

## Alternative: Use Playwright (No API Needed)

If Twitter API is too complex, you can use **Playwright automation** (same as LinkedIn):

```bash
# Already installed if LinkedIn works
pip install playwright
playwright install chromium
```

### Add to .env for Playwright method:

```bash
# Twitter Credentials (for Playwright login)
TWITTER_EMAIL=your_email@example.com
TWITTER_USERNAME=your_username
TWITTER_PASSWORD=your_password
```

---

## Twitter MCP Server Features

Once configured, the Twitter MCP server supports:

| Function | Description |
|----------|-------------|
| `post_tweet` | Post a tweet |
| `get_user_info` | Get user profile info |
| `get_timeline` | Get recent tweets |
| `delete_tweet` | Delete a tweet |
| `like_tweet` | Like a tweet |
| `retweet` | Retweet a post |

---

## Usage Examples

### Post a Tweet via AI Employee

Create a task file in `Inbox/`:

```markdown
# Tweet about AI Automation

Post to Twitter: "Just automated my entire workflow with AI! 🤖 The future is here. #AI #Automation"

## Instructions
- Use the Twitter MCP server
- Schedule for 9:00 AM EST
- Track engagement after 24 hours
```

### Generate Twitter Content

```bash
python scripts/generate_linkedin_content.py --platform twitter
```

---

## Troubleshooting

### Error: "403 Forbidden"
- Your app permissions might be "Read Only"
- Go to developer portal → App Settings → Permissions → Change to "Read and Write"
- Regenerate Access Tokens after changing permissions

### Error: "429 Rate Limit Exceeded"
- Free tier has posting limits
- Wait 15 minutes before retrying
- Consider upgrading tier for more limits

### Error: "32 Could not authenticate"
- Check your credentials in .env
- Make sure Access Token was generated AFTER setting permissions to "Read and Write"
- Verify system clock is correct (OAuth is time-sensitive)

---

## Twitter API Free Tier Limits (2026)

| Action | Limit | Period |
|--------|-------|--------|
| Post Tweet | 50 | 3 hours |
| Get Timeline | 15 | 15 minutes |
| User Lookup | 100 | 24 hours |
| Like/Retweet | 1000 | 24 hours |

For most AI Employee use cases, this is sufficient.

---

## Next Steps

1. Get API credentials from developer.twitter.com
2. Add to .env
3. Test connection: `python mcp-servers/twitter-mcp/server.py --test`
4. Create first Twitter posting task
5. Verify tweet appears on your profile
