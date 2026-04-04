# Instagram + Facebook Connection Guide

## How to Connect Instagram to Facebook Page

---

## Method 1: Connect via Instagram App (Easiest)

### Step 1: Download Instagram App
1. Install Instagram app on your phone
2. Login with `codebyduaa` account

### Step 2: Create/Connect Facebook Page
1. Go to your **Instagram Profile**
2. Tap **Menu** (three lines ≡)
3. Tap **Settings and privacy**
4. Tap **Meta Accounts Center**
5. Tap **Accounts**
6. Tap **Add Facebook account**
7. Login with your Facebook account

### Step 3: Connect Instagram to Facebook Page
1. In **Meta Accounts Center**
2. Tap **Professional Dashboard**
3. Tap **Link your Facebook page**
4. Select or create your Facebook Page
5. Confirm the connection

---

## Method 2: Using Facebook Business Manager

### Step 1: Go to Facebook Business Suite
1. Visit: https://www.facebook.com/business/suite
2. Login with your Facebook account

### Step 2: Create Facebook Page (if you don't have one)
1. Click **Create Page**
2. Enter Page name: `CodeByDuaa` (or your choice)
3. Select category: `Personal Blog` or `Technology`
4. Add description
5. Create Page

### Step 3: Connect Instagram
1. In Business Suite, click **Settings** (top left)
2. Click **Instagram Accounts** (left sidebar)
3. Click **Connect Account**
4. Login to Instagram (`codebyduaa`)
5. Confirm the connection

---

## Method 3: Quick Setup (Recommended for AI Employee)

### For Browser Automation (No API needed)

Your AI Employee already uses **browser automation** which is FREE and doesn't require API connection!

**Just test your Instagram:**

```bash
# Test Instagram automation
python scripts/test_instagram.py
```

This will:
1. Open Instagram in browser
2. Login with `codebyduaa` / `pirzada266`
3. Show you it's working

---

## How to Post to Instagram with AI Employee

### Option 1: Using Browser Automation (FREE - Already Working)

```bash
# Post image to Instagram
python scripts/instagram_post.py --image "path/to/image.jpg" --caption "Your caption here"

# Post story
python scripts/instagram_post.py --image "path/to/image.jpg" --story

# Test connection
python scripts/test_instagram.py
```

### Option 2: Using Facebook API (Requires setup)

If you want API-based posting (more reliable), follow these steps:

#### Step 1: Create Facebook App
1. Go to: https://developers.facebook.com/apps
2. Click **Create App**
3. Select **Use Cases**: Business
4. Enter App Name: `AI Employee Instagram`
5. Click **Create App**

#### Step 2: Add Instagram Products
1. In App Dashboard, click **Add Products**
2. Add **Instagram Graph API**
3. Configure permissions

#### Step 3: Get Instagram User ID
1. Go to: https://developers.facebook.com/tools/explorer/
2. Select your app
3. Get User ID for `codebyduaa`

#### Step 4: Generate Access Token
1. Go to: https://developers.facebook.com/tools/accesstoken/
2. Generate short-lived token
3. Exchange for long-lived token (60 days)

#### Step 5: Update .env File
```bash
INSTAGRAM_USER_ID=your_actual_user_id_here
INSTAGRAM_ACCESS_TOKEN=your_actual_token_here
```

---

## Quick Test - Check Your Instagram Status

Run this command to test:

```bash
cd C:\Users\Acer\Hackathon-0-Personal-AI-Employee
python scripts/test_instagram.py
```

---

## Recommended Approach for You

**Use Browser Automation (Already Working!)**

Why?
- ✅ No API setup needed
- ✅ No Facebook Developer account needed
- ✅ No App creation needed
- ✅ No token expiration issues
- ✅ Already configured in your system

**Just use:**
```bash
python scripts/instagram_post.py --image "photo.jpg" --caption "My post!"
```

---

## Troubleshooting

### Instagram Login Failed?
1. Check credentials in `.env`:
   - INSTAGRAM_USERNAME=codebyduaa
   - INSTAGRAM_PASSWORD=pirzada266

2. Enable 2-Factor Authentication on Instagram
3. Generate App Password if needed

### Two-Factor Authentication Issues?
If Instagram asks for 2FA:
1. Open Instagram on phone
2. Go to Settings → Security → Two-Factor Authentication
3. Generate App Password
4. Use App Password in `.env` instead

### Account Locked?
1. Wait a few hours
2. Try again from different IP
3. Use phone app to verify account

---

## Summary

**You DON'T need to connect Instagram to Facebook** for the AI Employee to work!

The browser automation already works. Just run:

```bash
python scripts/test_instagram.py
```

To post:
```bash
python scripts/instagram_post.py --image "your_image.jpg" --caption "Your caption"
```

**Facebook API connection is OPTIONAL** - only needed if you want API-based posting instead of browser automation.
