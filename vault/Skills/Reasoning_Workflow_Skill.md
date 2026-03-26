# Reasoning Workflow Skill

## Objective
This skill instructs the AI employee to analyze incoming tasks from the Inbox and create detailed action plans without executing the tasks.

---

## Step 1: Read Task from Inbox
1. Monitor `vault/Inbox/` for new markdown files
2. Read the entire task content
3. Understand the requirements, context, and constraints

---

## Step 2: Analyze the Task
Identify:
- Core objective - what needs to be accomplished
- Dependencies - resources, information, or approvals needed
- Complexity - simple, moderate, or complex
- Risks or blockers
- Expected deliverables

---

## Step 3: Create Plan File

### Location
Save to: `vault/Needs_Action/Plan_<timestamp>.md`

Example: `vault/Needs_Action/Plan_20260224_143022.md`

### Format

```markdown
# Task Plan

## Original Task
[Paste or summarize the original task content here]

---
*Source: vault/Inbox/<filename>.md*
*Created: YYYY-MM-DD HH:MM:SS*

---

## Objective
[Clear, concise statement of what this task aims to achieve]

---

## Step-by-Step Plan

1. **[Step 1 title]**
   - Action: [What needs to be done]
   - Output: [Expected result]
   - Notes: [Any important details]

2. **[Step 2 title]**
   - Action: [What needs to be done]
   - Output: [Expected result]
   - Notes: [Any important details]

[Continue as needed...]

---

## Priority
- [ ] High
- [ ] Medium
- [ ] Low

---

## Requires Human Approval?
- [ ] Yes
- [ ] No

*If Yes, specify what needs approval:*

---

## Suggested Output
[Describe the format and content of the final deliverable]

---

## Estimated Complexity
- [ ] Simple (1-2 steps, straightforward)
- [ ] Moderate (3-5 steps, some coordination)
- [ ] Complex (6+ steps, multiple dependencies)

---

## Notes
[Any additional context, assumptions, or considerations]

---

*Plan created by: AI Employee*
*Status: Ready for review*
```

---

## Step 4: Confirmation
After creating the plan file, output:

```
✓ Plan created: vault/Needs_Action/Plan_<timestamp>.md
```

---

## Important Rules

1. **DO NOT EXECUTE** - Only create plans, never perform the actual work
2. **BE THOROUGH** - Plans should be detailed enough for anyone to follow
3. **ASK IF UNCLEAR** - If the task is ambiguous, note it in the plan
4. **USE TIMESTAMPS** - Format: YYYYMMDD_HHMMSS for unique filenames
5. **BE REALISTIC** - Don't overpromise in the plan

---

## Output Example

```
📧 New task detected: vault/Inbox/create_report.md
📋 Analyzing requirements...
📝 Creating plan...
✓ Plan created: vault/Needs_Action/Plan_20260224_143022.md
```

**End of Skill**
