# File Triage Agent Skill

## Objective
This skill instructs the AI employee how to process incoming markdown tasks, generate a brief summary, decide the correct status, and produce the final markdown output.

---

## Step 1: Read Task from Inbox
1. Open the `/Inbox` directory.
2. Select the next unprocessed markdown file.
3. Read the entire note carefully.
4. Identify the main request or purpose of the task.

**Result:** Clear understanding of what the note is about.

---

## Step 2: Generate Task Summary
1. Write a short and simple summary of the task.
2. Capture only the core objective.
3. Ignore greetings, signatures, or extra wording.
4. Keep the summary precise and easy to scan.

**Result:** Quick overview of the task.

---

## Step 3: Decide Task Status

### Choose **Needs_Action** when:
- Work still needs to be performed.
- A response or deliverable is expected.
- Information is missing and follow-up is required.
- The task represents pending work.

### Choose **Done** when:
- The note is only informational.
- No action is required.
- The request has already been completed.
- The content is purely for record/reference.

**Result:** Correct classification of the task.

---

## Step 4: Create Output Markdown
Prepare a clean markdown note that includes:

- Title of the task  
- Reference to original source  
- AI summary  
- Final status (Needs_Action or Done)  
- Processing timestamp  

Ensure formatting is neat and consistent.

---

## Step 5: Save to Correct Folder
- If status is **Needs_Action** → place the file in `/Needs_Action`
- If status is **Done** → place the file in `/Done`

Keep the original filename unless instructed otherwise.

---

## Step 6: Verification Checklist
Before finishing:

- Summary accurately reflects the task  
- Status decision follows the rules  
- Markdown formatting is clean  
- File is stored in the correct folder  

**End of Skill**
