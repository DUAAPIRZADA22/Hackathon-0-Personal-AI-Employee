# accounting-manager

Track income and expenses with automatic monthly accounting.

---

## Purpose

Maintain a running log of financial transactions in `AI_Employee_Vault/Accounting/Current_Month.md`. Automatically calculate totals and generate weekly summaries.

---

## Usage

### Add an Entry

```bash
python scripts/accounting_manager.py --add-entry \
  --date 2026-02-25 \
  --type income \
  --amount 5000 \
  --description "Client payment for Project A"
```

### View Weekly Summary

```bash
python scripts/accounting_manager.py --weekly-summary
```

### View Totals

```bash
python scripts/accounting_manager.py --totals
```

---

## Entry Format

Each entry is appended to `Current_Month.md`:

```markdown
| Date | Type | Amount | Description |
|------|------|--------|-------------|
| 2026-02-25 | Income | $5000.00 | Client payment |
```

---

## Transaction Types

| Type | Description |
|------|-------------|
| `income` | Money received |
| `expense` | Money spent |

---

## File Management

- File: `AI_Employee_Vault/Accounting/Current_Month.md`
- Created automatically if missing
- Entries are appended, never overwritten
- Format: Markdown table

---

## Summary Features

**Weekly Summary:**
- Shows transactions from last 7 days
- Calculates income and expense for the period

**Totals:**
- Total income (all time)
- Total expense (all time)
- Net balance

---

## Input Validation

- Date must be YYYY-MM-DD format
- Type must be `income` or `expense`
- Amount must be a positive number
- Description is required

---

## Output Messages

| Result | Message |
|--------|---------|
| Entry added | `ENTRY_ADDED` |
| Summary generated | Summary table printed |
| Totals calculated | Totals printed |
| Error | `ERROR: <reason>` |
