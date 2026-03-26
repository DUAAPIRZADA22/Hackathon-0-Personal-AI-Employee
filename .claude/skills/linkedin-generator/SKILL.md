# linkedin-generator

Automatically generate LinkedIn posts based on your AI Employee activity.

---

## Purpose

Generates professional LinkedIn content about your AI Employee's accomplishments and posts it automatically.

---

## Usage

### Generate a LinkedIn Post (Test)

```bash
python scripts/generate_linkedin_content.py --dry-run
```

### Create LinkedIn Posting Task

```bash
python scripts/generate_linkedin_content.py
```

This creates a task in `AI_Employee_Vault/Inbox/` that will be processed by the AI Employee.

---

## How It Works

### Content Generation

1. **Analyzes recent activity** from `AI_Employee_Vault/Done/`
2. **Summarizes accomplishments** from the last 7 days
3. **Generates professional post** using templates
4. **Creates task** for LinkedIn poster
5. **Posts automatically** via Playwright

### Post Templates

The generator rotates between 3 professional templates:

1. **Achievement Focused** - Highlights accomplishments
2. **Learning Focused** - Emphasizes continuous improvement
3. **Simple Update** - Straightforward progress update

---

## Integration with Main Pipeline

LinkedIn posting is now integrated into `run_ai_employee.py`:

```
AI Employee Cycle:
1. Check Gmail
2. Process Inbox
3. Ralph Wiggum chaining
4. LinkedIn posting (NEW!)
```

When a `linkedin_post_*.md` task is found in `Needs_Action/`, it automatically:
- Extracts the post content
- Posts to LinkedIn via Playwright
- Moves task to Done/

---

## Scheduling LinkedIn Posts

### Weekly LinkedIn Posts

Create a scheduled task to generate content every week:

**Windows Task Scheduler:**
```
Trigger: Weekly
Day: Monday
Time: 9:00 AM
Action: python scripts\generate_linkedin_content.py
```

**Or generate manually:**
```bash
python scripts/generate_linkedin_content.py
```

---

## Requirements

- **Playwright** must be installed:
  ```bash
  pip install playwright
  playwright install chromium
  ```

- **LinkedIn credentials** in `.env`:
  ```bash
  LINKEDIN_EMAIL=your-email@example.com
  LINKEDIN_PASSWORD=your-password
  ```

---

## Output

```
[CREATED] LinkedIn task: linkedin_post_20260317_123456.md
[CONTENT_PREVIEW] 🚀 Another productive week with my AI Employee!...
[SUCCESS] LinkedIn posting task created!
```

---

## Example Generated Post

```
🚀 Another productive week with my AI Employee!

I'm excited to share what we've accomplished:

- Completed 15 tasks this week
- Improved system efficiency
- Enhanced automation capabilities

The automation continues to improve efficiency and save time every day.

#AI #Automation #Productivity #Tech #Innovation
What automation tools are you using? Let me know in the comments!
```

---

## Troubleshooting

### LinkedIn posting fails

**Check Playwright is installed:**
```bash
pip show playwright
playwright install chromium
```

**Check credentials:**
```bash
echo $LINKEDIN_EMAIL
echo $LINKEDIN_PASSWORD
```

### Task not being processed

Make sure task is in `Needs_Action/` not `Inbox/`:
```bash
mv AI_Employee_Vault/Inbox/linkedin_post_*.md AI_Employee_Vault/Needs_Action/
```

---

## Manual LinkedIn Posting

To post directly without creating a task:

```bash
python scripts/post_linkedin.py --content "Your post content here"
```

This will open a browser, log in to LinkedIn, and post your content.
