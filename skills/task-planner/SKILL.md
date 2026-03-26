# Task Planner

## Skill Purpose

The Task Planner skill is responsible for reading incoming tasks from the Inbox and transforming them into clear, structured execution plans. It serves as the reasoning layer of the AI Employee, ensuring that every task is properly analyzed, broken down, and prepared for execution before any work begins.

---

## Workflow Overview

1. Read the task from the Inbox
2. Analyze the intent and objective
3. Break the task into logical execution steps
4. Assign an appropriate priority level
5. Determine whether human approval is required
6. Generate and save a structured Plan.md file inside Needs_Action

---

## Procedure

### Step 1: Access the Inbox

Navigate to the Inbox directory and identify the next unprocessed task file.

- Open the Inbox folder
- Select the first available markdown file
- Read the complete contents of the task
- Note the filename for reference

### Step 2: Analyze Intent and Objective

Carefully examine the task to understand what is being requested.

- Identify the core request or problem statement
- Extract the desired outcome or deliverable
- Recognize any explicit constraints or requirements
- Note any implied needs based on context
- Identify the task type (informational, actionable, complex, simple)

### Step 3: Determine Priority Level

Assess the urgency and importance of the task.

Assign **High** priority when:
- The task contains urgent terminology (ASAP, urgent, immediately)
- Time-sensitive deadlines are mentioned
- The task blocks other work
- Critical issues or errors are reported

Assign **Medium** priority when:
- Standard operational tasks
- No explicit urgency mentioned
- Regular documentation or maintenance

Assign **Low** priority when:
- Informational or reference material
- Nice-to-have requests
- Future-oriented or speculative tasks

### Step 4: Assess Human Approval Requirement

Determine whether the task requires human intervention before execution.

Human approval is **Required** when:
- The task involves spending money or resources
- External communications need to be sent
- Decisions affect other people or systems
- Security or access changes are requested
- The task is ambiguous or lacks clarity
- Irreversible actions are involved

Human approval is **Not Required** when:
- Information gathering or research tasks
- Drafting documents for review
- Analysis or summarization work
- Internal documentation updates

### Step 5: Break Down the Task

Decompose the task into logical, sequential steps.

For each execution step:
- Provide a clear action title
- Describe what specific action must be taken
- Identify the expected output or result
- Note any dependencies or prerequisites
- Highlight potential risks or blockers

Structure steps in execution order:
- Information gathering comes before analysis
- Planning comes before execution
- Review comes before finalization

### Step 6: Generate the Plan File

Create a new markdown file in the Needs_Action directory.

**File Naming Convention:**
- Use format: Plan_YYYYMMDD_HHMMSS.md
- Example: Plan_20260224_143022.md

**Plan File Structure:**

```markdown
# Task Plan

## Original Task
[Brief summary or paste of the original task content]

*Source: Inbox/[filename].md*
*Created: [YYYY-MM-DD HH:MM:SS]*

---

## Objective
[Clear statement of what this task aims to accomplish]

---

## Priority
[High | Medium | Low]

---

## Requires Human Approval
[Yes | No]

[If Yes, specify: Approval needed for [reason]]

---

## Execution Plan

### Step 1: [Step Title]
**Action:** [Description of what to do]
**Output:** [Expected result]
**Notes:** [Any important details or considerations]

### Step 2: [Step Title]
**Action:** [Description of what to do]
**Output:** [Expected result]
**Notes:** [Any important details or considerations]

[Continue with additional steps as needed...]

---

## Estimated Complexity
[Simple | Moderate | Complex]

---

## Notes
[Any additional context, assumptions, or clarifications]

---

*Plan created by: Task Planner Skill*
*Status: Ready for execution*
```

### Step 7: Save and Confirm

- Write the plan file to the Needs_Action directory
- Verify the file was created successfully
- Output confirmation message:
  - Plan created: [filepath]
- Return to standby for next task

---

## Quality Standards

Every plan must meet these standards:

- **Clarity:** Each step must be unambiguous and actionable
- **Completeness:** All necessary steps are included
- **Order:** Steps follow a logical sequence
- **Feasibility:** The plan is realistic and achievable
- **Traceability:** Original task is referenced

---

## Error Handling

If the task cannot be planned:
- Note the reason in the plan file
- Mark priority as High for human review
- Specify what clarification is needed
- Save to Needs_Action with "REQUIRES CLARIFICATION" in the title

---

## Important Constraints

- This skill creates plans only. It does NOT execute tasks.
- Plans must be saved to Needs_Action, not any other folder.
- Every plan must reference its original task source.
- Use 24-hour timestamp format for unique filenames.
- Never skip the priority assessment step.
- When in doubt, mark human approval as Required.

---

## Output Format

After processing each task, the skill provides:

```
Task received: [task name]
Analyzing requirements...
Priority assigned: [High/Medium/Low]
Human approval: [Yes/No]
Plan created: Needs_Action/Plan_YYYYMMDD_HHMMSS.md
```

---

*End of Skill Documentation*
