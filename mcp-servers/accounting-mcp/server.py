#!/usr/bin/env python3
"""
Accounting MCP Server - Dedicated MCP server for accounting operations.

This server provides accounting functionality:
- Add income/expense entries
- Get financial totals
- Generate summaries

Usage:
    python mcp-servers/accounting-mcp/server.py

MCP Tools:
    - add_entry(date, type, amount, description)
    - get_totals()
    - get_summary(period)
"""

import os
import sys
import asyncio
import argparse
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent.parent
ACCOUNTING_FILE = PROJECT_ROOT / "AI_Employee_Vault" / "Accounting" / "Current_Month.md"

# Setup logging
logger = logging.getLogger("accounting-mcp")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)]
)
server = Server("accounting-mcp")
# =======================================


def ensure_accounting_file():
    """Create accounting file if not exists."""
    ACCOUNTING_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not ACCOUNTING_FILE.exists():
        content = f"""# Accounting - {datetime.now().strftime("%B %Y")}

## Transactions

| Date | Type | Amount | Description |
|------|------|--------|-------------|

"""
        ACCOUNTING_FILE.write_text(content, encoding='utf-8')


def add_entry(date: str, transaction_type: str, amount: float, description: str) -> dict[str, Any]:
    """Add accounting entry."""
    try:
        ensure_accounting_file()

        # Format entry
        formatted_amount = f"${amount:.2f}"
        type_formatted = transaction_type.capitalize()

        entry = f"| {date} | {type_formatted} | {formatted_amount} | {description} |\n"

        with open(ACCOUNTING_FILE, 'a', encoding='utf-8') as f:
            f.write(entry)

        logger.info(f"ENTRY_ADDED | {transaction_type} | ${amount}")
        return {"success": True, "date": date, "type": transaction_type, "amount": amount}
    except Exception as e:
        return {"success": False, "error": str(e)}


def parse_totals() -> dict[str, Any]:
    """Parse accounting totals."""
    if not ACCOUNTING_FILE.exists():
        return {"income": 0, "expense": 0, "balance": 0}

    try:
        content = ACCOUNTING_FILE.read_text(encoding='utf-8')
        income = 0.0
        expense = 0.0

        for line in content.split('\n'):
            if line.startswith('|') and not line.startswith('|--') and not line.startswith('| Date'):
                parts = line.split('|')
                if len(parts) >= 4:
                    t_type = parts[2].strip().lower()
                    amount_str = parts[3].strip().replace('$', '').replace(',', '')
                    try:
                        amt = float(amount_str)
                        if t_type == 'income':
                            income += amt
                        elif t_type == 'expense':
                            expense += amt
                    except:
                        continue

        return {
            "success": True,
            "income": income,
            "expense": expense,
            "balance": income - expense
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="add_entry",
            description="Add income or expense entry",
            inputSchema={
                "type": "object",
                "properties": {
                    "date": {"type": "string", "description": "Date (YYYY-MM-DD)"},
                    "type": {"type": "string", "description": "Type (income/expense)"},
                    "amount": {"type": "number", "description": "Amount"},
                    "description": {"type": "string", "description": "Description"}
                },
                "required": ["date", "type", "amount", "description"]
            }
        ),
        Tool(
            name="get_totals",
            description="Get total income, expense, and balance",
            inputSchema={"type": "object", "properties": {}}
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "add_entry":
        result = add_entry(
            date=arguments["date"],
            transaction_type=arguments["type"],
            amount=arguments["amount"],
            description=arguments["description"]
        )
        return [TextContent(type="text", text=str(result))]
    elif name == "get_totals":
        result = parse_totals()
        return [TextContent(type="text", text=str(result))]
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    logger.info("Accounting MCP Server Started")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Accounting MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    args = parser.parse_args()

    if args.test:
        print("Accounting MCP Server - Test Mode")
        print(f"Accounting File: {ACCOUNTING_FILE}")
        print(f"Available Tools: add_entry, get_totals")
    else:
        asyncio.run(main())
