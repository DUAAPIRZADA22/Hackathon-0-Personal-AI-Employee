#!/usr/bin/env python3
"""
Accounting Manager - Track income and expenses.

Usage:
    python scripts/accounting_manager.py --add-entry --date 2026-02-25 --type income --amount 5000 --description "Payment"
    python scripts/accounting_manager.py --weekly-summary
    python scripts/accounting_manager.py --totals
"""

import os
import sys
import re
import argparse
from datetime import datetime, timedelta
from pathlib import Path

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent
ACCOUNTING_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Accounting"
CURRENT_MONTH_FILE = ACCOUNTING_DIR / "Current_Month.md"
# =======================================


def ensure_accounting_file():
    """Create accounting file with header if it doesn't exist."""
    ACCOUNTING_DIR.mkdir(parents=True, exist_ok=True)

    if not CURRENT_MONTH_FILE.exists():
        header = f"""# Accounting - {datetime.now().strftime("%B %Y")}

## Transactions

| Date | Type | Amount | Description |
|------|------|--------|-------------|

"""
        CURRENT_MONTH_FILE.write_text(header, encoding='utf-8')
        return True
    return False


def validate_date(date_str):
    """Validate date format YYYY-MM-DD."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_type(transaction_type):
    """Validate transaction type."""
    return transaction_type.lower() in ['income', 'expense']


def validate_amount(amount_str):
    """Validate and convert amount."""
    try:
        amount = float(amount_str)
        return amount > 0, amount
    except ValueError:
        return False, 0


def add_entry(date, transaction_type, amount, description):
    """Add an accounting entry to the current month file."""
    # Validate inputs
    if not validate_date(date):
        print("ERROR: Invalid date format. Use YYYY-MM-DD")
        return False

    if not validate_type(transaction_type):
        print("ERROR: Type must be 'income' or 'expense'")
        return False

    valid, amount = validate_amount(amount)
    if not valid:
        print("ERROR: Amount must be a positive number")
        return False

    if not description or not description.strip():
        print("ERROR: Description cannot be empty")
        return False

    # Ensure file exists
    ensure_accounting_file()

    # Format amount with dollar sign
    formatted_amount = f"${amount:.2f}"
    transaction_type_formatted = transaction_type.capitalize()

    # Parse date for display
    try:
        date_obj = datetime.strptime(date, "%Y-%m-%d")
        formatted_date = date_obj.strftime("%Y-%m-%d")
    except:
        formatted_date = date

    # Create entry
    entry = f"| {formatted_date} | {transaction_type_formatted} | {formatted_amount} | {description.strip()} |\n"

    # Append to file
    try:
        with open(CURRENT_MONTH_FILE, 'a', encoding='utf-8') as f:
            f.write(entry)
        print("ENTRY_ADDED")
        return True
    except Exception as e:
        print(f"ERROR: Failed to write entry - {e}")
        return False


def parse_entries():
    """Parse all entries from the accounting file."""
    if not CURRENT_MONTH_FILE.exists():
        return []

    entries = []
    content = CURRENT_MONTH_FILE.read_text(encoding='utf-8')

    # Find table rows
    for line in content.split('\n'):
        if line.startswith('|') and not line.startswith('|--') and not line.startswith('| Date'):
            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 5:
                entries.append({
                    'date': parts[1],
                    'type': parts[2].lower(),
                    'amount': parts[3],
                    'description': parts[4]
                })

    return entries


def parse_amount(amount_str):
    """Parse amount string (remove $ and convert to float)."""
    try:
        return float(amount_str.replace('$', '').replace(',', ''))
    except:
        return 0.0


def generate_weekly_summary():
    """Generate and print weekly summary."""
    entries = parse_entries()

    if not entries:
        print("No entries found")
        return

    # Calculate date range (last 7 days)
    today = datetime.now()
    week_ago = today - timedelta(days=7)

    # Filter entries from last 7 days
    weekly_entries = []
    for entry in entries:
        try:
            entry_date = datetime.strptime(entry['date'], "%Y-%m-%d")
            if week_ago <= entry_date <= today:
                weekly_entries.append(entry)
        except:
            continue

    if not weekly_entries:
        print("No entries in the last 7 days")
        return

    # Calculate totals
    weekly_income = 0.0
    weekly_expense = 0.0

    for entry in weekly_entries:
        amount = parse_amount(entry['amount'])
        if entry['type'] == 'income':
            weekly_income += amount
        else:
            weekly_expense += amount

    # Print summary
    print()
    print("=" * 60)
    print(f"            WEEKLY SUMMARY ({week_ago.strftime('%Y-%m-%d')} to {today.strftime('%Y-%m-%d')})")
    print("=" * 60)
    print()
    print(f"Total Income:    ${weekly_income:,.2f}")
    print(f"Total Expense:   ${weekly_expense:,.2f}")
    print(f"Net Balance:     ${weekly_income - weekly_expense:,.2f}")
    print()
    print(f"Transactions:    {len(weekly_entries)}")
    print("=" * 60)
    print()


def calculate_totals():
    """Calculate and print total income and expense."""
    entries = parse_entries()

    if not entries:
        print("No entries found")
        return

    total_income = 0.0
    total_expense = 0.0

    for entry in entries:
        amount = parse_amount(entry['amount'])
        if entry['type'] == 'income':
            total_income += amount
        else:
            total_expense += amount

    net_balance = total_income - total_expense

    # Print totals
    print()
    print("=" * 50)
    print("              ACCOUNTING TOTALS")
    print("=" * 50)
    print()
    print(f"Total Income:    ${total_income:,.2f}")
    print(f"Total Expense:   ${total_expense:,.2f}")
    print(f"Net Balance:     ${net_balance:,.2f}")
    print()
    print(f"Total Entries:   {len(entries)}")
    print("=" * 50)
    print()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Accounting Manager")
    parser.add_argument("--add-entry", action="store_true", help="Add a new entry")
    parser.add_argument("--date", help="Transaction date (YYYY-MM-DD)")
    parser.add_argument("--type", choices=['income', 'expense'], help="Transaction type")
    parser.add_argument("--amount", help="Transaction amount")
    parser.add_argument("--description", help="Transaction description")
    parser.add_argument("--weekly-summary", action="store_true", help="Show weekly summary")
    parser.add_argument("--totals", action="store_true", help="Show total income and expense")

    args = parser.parse_args()

    if args.add_entry:
        if not all([args.date, args.type, args.amount, args.description]):
            print("ERROR: --date, --type, --amount, and --description required for --add-entry")
            sys.exit(1)
        success = add_entry(args.date, args.type, args.amount, args.description)
        sys.exit(0 if success else 1)

    elif args.weekly_summary:
        generate_weekly_summary()
        sys.exit(0)

    elif args.totals:
        calculate_totals()
        sys.exit(0)

    else:
        print("ERROR: No action specified. Use --add-entry, --weekly-summary, or --totals")
        sys.exit(1)


if __name__ == "__main__":
    main()
