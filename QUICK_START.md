# AI Employee - Quick Reference Card

## 🚀 On Your New Laptop - Do This:

### 1. Copy the Project Folder
```
Copy entire "Hackathon-0-Personal-AI-Employee" folder to new laptop
```

### 2. Run Setup
```bash
cd C:\Hackathon-0-Personal-AI-Employee
setup_on_new_laptop.bat
```

### 3. Add Your Credentials
Edit `.env` file:
```env
TWITTER_USERNAME=your-username
TWITTER_PASSWORD=your-password

INSTAGRAM_USERNAME=your-username
INSTAGRAM_PASSWORD=your-password
```

### 4. Start Everything
```bash
# Activate environment
venv\Scripts\activate

# Start dashboard
python dashboard\app.py

# In new terminal, start daemons
python scripts\run_ai_employee.py --daemon
```

---

## 📱 Usage Commands

### Twitter Post:
```bash
python scripts\twitter_automation.py --content "Your tweet here"
```

### Instagram Post:
```bash
python scripts\instagram_post.py --image "photo.jpg" --caption "Your caption"
```

### Instagram Story:
```bash
python scripts\instagram_post.py --image "story.jpg" --story
```

### Test Connections:
```bash
# Test Twitter
python scripts\test_twitter.py

# Test Instagram
python scripts\test_instagram.py
```

---

## 🌐 Dashboard

Open browser: **http://localhost:5000**

Shows:
- ✅ All daemons status
- ✅ Recent activity
- ✅ Task progress
- ✅ System resources

---

## 🔧 What's Included

| Feature | Twitter | Instagram |
|---------|---------|-----------|
| Post content | ✅ Free | ✅ Free |
| Upload images | ✅ | ✅ |
| Post stories | ❌ | ✅ |
| Auto hashtags | ✅ | ✅ |
| Schedule posts | ✅ | ✅ |
| Analytics | ✅ | ✅ |
| API costs | $0 | $0 |

---

## 📁 Project Structure

```
AI_Employee/
├── dashboard/
│   └── app.py              # Web dashboard
├── scripts/
│   ├── twitter_automation.py    # Twitter posting
│   ├── instagram_post.py        # Instagram posting
│   ├── run_ai_employee.py       # Main orchestrator
│   ├── watch_gmail.py           # Email watcher
│   └── whatsapp_watcher.py      # WhatsApp integration
├── AI_Employee_Vault/
│   ├── Inbox/               # New tasks
│   ├── Needs_Action/        # Active tasks
│   ├── Done/                # Completed
│   └── Reports/             # Activity logs
├── .env                     # Your credentials
└── setup_on_new_laptop.bat  # One-click setup
```

---

## ⚡ Quick Commands

```bash
# Check system status
python scripts\run_ai_employee.py --status

# Run once
python scripts\run_ai_employee.py --once

# Start all services
python scripts\run_ai_employee.py --daemon

# View logs
type logs\ai_employee.log

# Start dashboard
python dashboard\app.py
```

---

## 🎯 What You Can Do

- ✅ Auto-post to Twitter (FREE)
- ✅ Auto-post to Instagram (FREE)
- ✅ Monitor Gmail automatically
- ✅ Watch WhatsApp messages
- ✅ Track accounting/invoices
- ✅ Generate CEO briefings
- ✅ Manage tasks automatically
- ✅ Schedule LinkedIn posts
- ✅ Log all activity
- ✅ Monitor everything from dashboard

---

## 🆘 Troubleshooting

**Problem:** Chrome not opening
**Fix:** Install Google Chrome browser

**Problem:** Login failed
**Fix:** Check username/password in `.env`

**Problem:** Module not found
**Fix:** Run `venv\Scripts\activate` then `pip install -r requirements.txt`

**Problem:** Port 5000 in use
**Fix:** Change port in `dashboard/app.py` or close other apps

---

## ✅ Checklist

- [ ] Python installed (3.8+)
- [ ] Project folder copied
- [ ] Setup script run
- [ ] .env configured
- [ ] Twitter tested
- [ ] Instagram tested
- [ ] Dashboard running
- [ ] Daemons started

---

## 📞 Need Help?

Check the dashboard at http://localhost:5000
Review logs in `AI_Employee_Vault/Logs/`

---

**Ready to automate! 🚀**
