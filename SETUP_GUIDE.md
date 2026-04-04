# AI Employee - Complete Setup Guide for New Laptop

## 📋 What You'll Need

- **Windows** laptop (Windows 10/11)
- **Python 3.8+** installed
- **500MB** free disk space
- **Twitter account** (username/password)
- **Instagram account** (username/password)
- **Internet connection**

---

## 🚀 Quick Setup (10 Minutes)

### Step 1: Copy Files to New Laptop

Copy this entire folder to your new laptop:
```
C:\AI_Employee\
```

### Step 2: Install Python

1. Download: https://www.python.org/downloads/
2. Install Python (check "Add to PATH")
3. Open Command Prompt and verify:
```bash
python --version
```

### Step 3: Create Virtual Environment

```bash
cd C:\AI_Employee
python -m venv venv
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install selenium webdriver-manager instagrapi requests flask psutil
```

### Step 5: Configure Environment Variables

Create a `.env` file with your credentials:

```env
# Twitter Credentials
TWITTER_USERNAME=your-twitter-username
TWITTER_PASSWORD=your-twitter-password

# Instagram Credentials
INSTAGRAM_USERNAME=your-instagram-username
INSTAGRAM_PASSWORD=your-instagram-password

# Email Settings
EMAIL_ADDRESS=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

### Step 6: Test the Setup

```bash
# Test Twitter
python scripts\test_twitter.py

# Test Instagram
python scripts\test_instagram.py

# Start Dashboard
python dashboard\app.py
```

---

## 📱 Twitter Automation

**Features:**
- ✅ Post tweets automatically
- ✅ Schedule tweets
- ✅ Track analytics
- ✅ No API costs

**Usage:**
```bash
python scripts\twitter_automation.py --content "Your tweet here"
```

---

## 📸 Instagram Automation

**Features:**
- ✅ Upload photos/videos
- ✅ Post stories
- ✅ Auto-likes/comments
- ✅ Generate hashtags

**Usage:**
```bash
python scripts\instagram_post.py --image "photo.jpg" --caption "Your caption"
```

---

## 🎯 Dashboard Access

Open browser and go to:
```
http://localhost:5000
```

**Dashboard shows:**
- All daemons status
- Recent activity
- Task progress
- System resources

---

## 🔧 Troubleshooting

**Problem:** Chrome not opening
**Solution:** Install Google Chrome browser

**Problem:** Module not found
**Solution:** Run `pip install -r requirements.txt`

**Problem:** Login failed
**Solution:** Check username/password in `.env`

---

## 📞 Support

If you encounter issues:
1. Check the logs in `AI_Employee_Vault/Logs/`
2. Run `python scripts\diagnostics.py`
3. Check dashboard at http://localhost:5000

---

## ✅ Ready to Use!

Once setup is complete, you can:
- Post to Twitter automatically
- Post to Instagram automatically
- Monitor everything from the dashboard
- Schedule posts in advance
- Track all activity

**Enjoy your AI Employee!** 🚀
