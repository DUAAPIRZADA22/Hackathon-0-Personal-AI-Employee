---
description: Analyze incoming tasks, generate plans, execute steps sequentially, and track completion.
arguments:
  - name: task_file
    description: Path to the task file to process
    type: string
    required: true
  - name: action
    description: Action to take: analyze, plan, execute, resume
    type: string
    required: false
    default: analyze
---

# Task Handler Skill

Orchestrates task execution from analysis to completion.

## Workflow

1. **Analyze** - Read and understand the task
2. **Plan** - Generate plan.md with execution steps
3. **Execute** - Run steps sequentially
4. **Validate** - Check results after each step
5. **Complete** - Mark task as done or handle errors

## Usage

```
/task-handler /path/to/task.md
/task-handler /path/to/task.md --action plan
/task-handler /path/to/task.md --action execute
/task-handler /path/to/task.md --action resume
```

## Features
- Automatic skill invocation (Odoo, social, email, etc.)
- Step-by-step execution with validation
- Error handling and retry logic
- Progress tracking
- Resume from failed steps

## Plan Format

The generated plan.md follows this structure:
```markdown
# Plan: [Task Name]

## Objective
[What needs to be accomplished]

## Steps
1. [First step]
2. [Second step]
3. [Third step]

## Progress
- [ ] Step 1
- [ ] Step 2
- [ ] Step 3

## Status
IN_PROGRESS | COMPLETED | FAILED
```
