#!/usr/bin/env python3
"""
Odoo Accounting MCP Server - Enhanced with JSON-RPC API.

This server connects to Odoo Community via JSON-RPC and provides:
- Create accounting entries (invoices/expenses)
- List invoices with filters
- Record payments
- Get financial reports
- Query account balances

Requirements:
- Odoo Community Edition installed locally or cloud instance
- JSON-RPC endpoints enabled
- Accounting module configured

Usage:
    python mcp-servers/odoo-mcp/server.py
    python mcp-servers/odoo-mcp/server.py --test

Configuration (.env):
    ODOO_URL=http://localhost:8069
    ODOO_DB=odoo
    ODOO_USERNAME=admin
    ODOO_PASSWORD=admin
"""

import os
import sys
import json
import asyncio
import logging
import time
import xmlrpc.client
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Odoo connection (from environment)
ODOO_URL = os.environ.get("ODOO_URL", "http://localhost:8069")
ODOO_DB = os.environ.get("ODOO_DB", "odoo")
ODOO_USERNAME = os.environ.get("ODOO_USERNAME", "admin")
ODOO_PASSWORD = os.environ.get("ODOO_PASSWORD", "admin")

# Retry configuration
MAX_RETRY_ATTEMPTS = 3
RETRY_DELAY = 5  # seconds

# Vault accounting file (for backup/sync)
VAULT_ACCOUNTING = PROJECT_ROOT / "AI_Employee_Vault" / "Accounting" / "Current_Month.md"

# Logging
ODOO_LOG = PROJECT_ROOT / "logs" / "odoo_mcp.log"
ODOO_LOG.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(ODOO_LOG, encoding='utf-8'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("odoo-mcp")
server = Server("odoo-mcp")
# =======================================


class OdooClient:
    """Odoo client with retry logic and error handling."""

    def __init__(self):
        self.models: Optional[xmlrpc.client.ServerProxy] = None
        self.uid: Optional[int] = None
        self._connected = False

    def connect_with_retry(self) -> bool:
        """Connect to Odoo with retry logic."""
        for attempt in range(MAX_RETRY_ATTEMPTS):
            try:
                logger.info(f"[ATTEMPT {attempt + 1}/{MAX_RETRY_ATTEMPTS}] Connecting to Odoo at {ODOO_URL}")

                # Connect to common service
                common = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/common")

                # Authenticate
                self.uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})

                if not self.uid:
                    logger.error(f"Authentication failed for user {ODOO_USERNAME}")
                    if attempt < MAX_RETRY_ATTEMPTS - 1:
                        time.sleep(RETRY_DELAY)
                        continue
                    return False

                # Connect to models service
                self.models = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/object")

                self._connected = True
                logger.info(f"[CONNECTED] Odoo | DB: {ODOO_DB} | User: {ODOO_USERNAME} | UID: {self.uid}")
                return True

            except Exception as e:
                logger.error(f"[CONNECTION_ERROR] Attempt {attempt + 1}: {e}")
                if attempt < MAX_RETRY_ATTEMPTS - 1:
                    time.sleep(RETRY_DELAY)
                else:
                    logger.error("[CONNECTION_FAILED] Max retries reached")
                    return False

        return False

    def ensure_connected(self) -> bool:
        """Ensure connection is active."""
        if not self._connected:
            return self.connect_with_retry()
        return True

    def execute_kw(self, model: str, method: str, domain: list = None,
                   fields: list = None, kwargs: dict = None) -> Any:
        """Execute Odoo method with retry logic."""
        if not self.ensure_connected():
            return None

        for attempt in range(MAX_RETRY_ATTEMPTS):
            try:
                result = self.models.execute_kw(
                    ODOO_DB, self.uid, ODOO_PASSWORD,
                    model, method,
                    domain or [],
                    kwargs or {}
                )
                return result

            except Exception as e:
                logger.warning(f"[EXECUTE_ERROR] Attempt {attempt + 1}: {e}")
                if attempt < MAX_RETRY_ATTEMPTS - 1:
                    time.sleep(RETRY_DELAY)
                else:
                    logger.error(f"[EXECUTE_FAILED] {model}.{method}: {e}")
                    return None


# Global Odoo client
odoo_client = OdooClient()


def create_invoice(customer_id: int, product_lines: list, total_amount: float) -> dict[str, Any]:
    """
    Create an invoice in Odoo.

    Args:
        customer_id: Partner/Customer ID in Odoo
        product_lines: List of product lines [{"product_id": 1, "quantity": 2, "price": 100}]
        total_amount: Total invoice amount

    Returns:
        Dict with success status and invoice_id
    """
    logger.info(f"[CREATE_INVOICE] Customer: {customer_id} | Amount: ${total_amount}")

    try:
        # Check if Odoo is connected
        if not odoo_client.ensure_connected():
            return {"success": False, "error": "Odoo connection failed"}

        # Create invoice
        invoice_data = {
            "move_type": "out_invoice",
            "partner_id": customer_id,
            "invoice_date": datetime.now().strftime("%Y-%m-%d"),
            "invoice_line_ids": []
        }

        # Add product lines
        for line in product_lines:
            invoice_line = {
                "product_id": line.get("product_id"),
                "quantity": line.get("quantity", 1),
                "price_unit": line.get("price", 0)
            }
            invoice_data["invoice_line_ids"].append((0, 0, invoice_line))

        # Create the invoice via Odoo API
        invoice_id = odoo_client.execute_kw(
            "account.move",
            "create",
            kwargs={"vals": invoice_data}
        )

        if not invoice_id:
            return {"success": False, "error": "Failed to create invoice"}

        # Confirm the invoice
        odoo_client.execute_kw(
            "account.move",
            "action_post",
            kwargs=[invoice_id]
        )

        logger.info(f"[INVOICE_CREATED] ID: {invoice_id} | Amount: ${total_amount}")

        # Log to vault accounting
        _log_accounting_entry("invoice", invoice_id, total_amount, customer_id)

        return {
            "success": True,
            "invoice_id": invoice_id,
            "amount": total_amount,
            "customer_id": customer_id,
            "date": datetime.now().strftime("%Y-%m-%d")
        }

    except Exception as e:
        logger.error(f"[INVOICE_ERROR] {e}")
        return {"success": False, "error": str(e)}


def list_invoices(filters: dict = None) -> dict[str, Any]:
    """
    List invoices from Odoo with optional filters.

    Args:
        filters: Dict of filters {"customer_id": 1, "state": "posted", "date_from": "2026-01-01"}

    Returns:
        Dict with success status and list of invoices
    """
    logger.info(f"[LIST_INVOICES] Filters: {filters or 'None'}")

    try:
        if not odoo_client.ensure_connected():
            return {"success": False, "error": "Odoo connection failed"}

        # Build domain from filters
        domain = [["move_type", "=", "out_invoice"]]

        if filters:
            if "customer_id" in filters:
                domain.append(["partner_id", "=", filters["customer_id"]])
            if "state" in filters:
                domain.append(["state", "=", filters["state"]])
            if "date_from" in filters:
                domain.append(["invoice_date", ">=", filters["date_from"]])
            if "date_to" in filters:
                domain.append(["invoice_date", "<=", filters["date_to"]])

        # Search for invoices
        invoice_ids = odoo_client.execute_kw(
            "account.move",
            "search",
            kwargs={"domain": domain}
        )

        if not invoice_ids:
            return {"success": True, "invoices": [], "count": 0}

        # Read invoice details
        invoices = odoo_client.execute_kw(
            "account.move",
            "read",
            kwargs=[invoice_ids, ["id", "name", "partner_id", "amount_total", "state", "invoice_date"]]
        )

        logger.info(f"[INVOICES_FOUND] Count: {len(invoices)}")

        return {
            "success": True,
            "invoices": invoices,
            "count": len(invoices)
        }

    except Exception as e:
        logger.error(f"[LIST_ERROR] {e}")
        return {"success": False, "error": str(e)}


def record_payment(invoice_id: int, amount: float, payment_method: str = "manual") -> dict[str, Any]:
    """
    Record a payment for an invoice in Odoo.

    Args:
        invoice_id: Invoice ID to record payment for
        amount: Payment amount
        payment_method: Payment method (manual, wire, card, etc.)

    Returns:
        Dict with success status and payment_id
    """
    logger.info(f"[RECORD_PAYMENT] Invoice: {invoice_id} | Amount: ${amount} | Method: {payment_method}")

    try:
        if not odoo_client.ensure_connected():
            return {"success": False, "error": "Odoo connection failed"}

        # Get invoice details
        invoice = odoo_client.execute_kw(
            "account.move",
            "read",
            kwargs=[[invoice_id], ["partner_id", "amount_total", "state"]]
        )

        if not invoice:
            return {"success": False, "error": f"Invoice {invoice_id} not found"}

        invoice = invoice[0]

        # Find or create payment journal
        journal_id = odoo_client.execute_kw(
            "account.journal",
            "search",
            kwargs={"domain": [["type", "=", "bank"], ["company_id", "=", 1]], "limit": 1}
        )

        if not journal_id:
            return {"success": False, "error": "No payment journal found"}

        journal_id = journal_id[0]

        # Create payment
        payment_data = {
            "payment_type": "inbound",
            "partner_type": "customer",
            "partner_id": invoice["partner_id"][0],
            "amount": amount,
            "journal_id": journal_id,
            "move_journal_ids": [journal_id],
            "ref": f"Payment for invoice {invoice_id}",
            "payment_method_id": 1  # Default payment method
        }

        payment_id = odoo_client.execute_kw(
            "account.payment",
            "create",
            kwargs={"vals": payment_data}
        )

        if not payment_id:
            return {"success": False, "error": "Failed to create payment"}

        # Post the payment
        odoo_client.execute_kw(
            "account.payment",
            "action_post",
            kwargs=[payment_id]
        )

        # Reconcile with invoice
        odoo_client.execute_kw(
            "account.payment",
            "action_validate",
            kwargs=[payment_id]
        )

        logger.info(f"[PAYMENT_RECORDED] ID: {payment_id} | Invoice: {invoice_id} | Amount: ${amount}")

        # Log to vault accounting
        _log_accounting_entry("payment", payment_id, amount, invoice_id)

        return {
            "success": True,
            "payment_id": payment_id,
            "invoice_id": invoice_id,
            "amount": amount,
            "method": payment_method,
            "date": datetime.now().strftime("%Y-%m-%d")
        }

    except Exception as e:
        logger.error(f"[PAYMENT_ERROR] {e}")
        return {"success": False, "error": str(e)}


def get_account_balance(account_id: int) -> dict[str, Any]:
    """Get account balance from Odoo."""
    try:
        if not odoo_client.ensure_connected():
            return {"success": False, "error": "Odoo connection failed"}

        balance = odoo_client.execute_kw(
            "account.account",
            "read",
            kwargs=[[account_id], ["id", "name", "balance"]]
        )

        if balance:
            return {"success": True, "account": balance[0]}
        return {"success": False, "error": "Account not found"}

    except Exception as e:
        logger.error(f"[BALANCE_ERROR] {e}")
        return {"success": False, "error": str(e)}


def _log_accounting_entry(entry_type: str, entry_id: int, amount: float, reference: int):
    """Log accounting entry to vault accounting file."""
    try:
        VAULT_ACCOUNTING.parent.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Check if file exists and has header
        if not VAULT_ACCOUNTING.exists():
            header = f"""# Accounting - {datetime.now().strftime("%B %Y")}

## Transactions

| Date | Type | ID | Amount | Reference |
|------|------|-----|--------|-----------|

"""
            VAULT_ACCOUNTING.write_text(header, encoding='utf-8')

        # Append entry
        entry = f"| {timestamp.split()[0]} | {entry_type.upper()} | {entry_id} | ${amount:.2f} | {reference} |\n"

        with open(VAULT_ACCOUNTING, 'a', encoding='utf-8') as f:
            f.write(entry)

        logger.info(f"[ACCOUNTING_LOGGED] {entry_type.upper()} | {entry_id} | ${amount:.2f}")

    except Exception as e:
        logger.error(f"[VAULT_LOG_ERROR] {e}")


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="create_invoice",
            description="Create an invoice in Odoo",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {"type": "number", "description": "Customer/Partner ID"},
                    "product_lines": {
                        "type": "array",
                        "description": "Product lines",
                        "items": {
                            "type": "object",
                            "properties": {
                                "product_id": {"type": "number"},
                                "quantity": {"type": "number"},
                                "price": {"type": "number"}
                            }
                        }
                    },
                    "total_amount": {"type": "number", "description": "Total amount"}
                },
                "required": ["customer_id", "product_lines", "total_amount"]
            }
        ),
        Tool(
            name="list_invoices",
            description="List invoices from Odoo with optional filters",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {"type": "number", "description": "Filter by customer ID"},
                    "state": {"type": "string", "description": "Filter by state (draft, posted, paid)"},
                    "date_from": {"type": "string", "description": "Filter by date from (YYYY-MM-DD)"},
                    "date_to": {"type": "string", "description": "Filter by date to (YYYY-MM-DD)"}
                }
            }
        ),
        Tool(
            name="record_payment",
            description="Record a payment for an invoice",
            inputSchema={
                "type": "object",
                "properties": {
                    "invoice_id": {"type": "number", "description": "Invoice ID"},
                    "amount": {"type": "number", "description": "Payment amount"},
                    "payment_method": {"type": "string", "description": "Payment method (manual, wire, card)"}
                },
                "required": ["invoice_id", "amount"]
            }
        ),
        Tool(
            name="get_balance",
            description="Get account balance from Odoo",
            inputSchema={
                "type": "object",
                "properties": {
                    "account_id": {"type": "number", "description": "Account ID"}
                },
                "required": ["account_id"]
            }
        ),
        Tool(
            name="test_connection",
            description="Test Odoo connection",
            inputSchema={"type": "object", "properties": {}}
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "create_invoice":
        result = create_invoice(
            customer_id=arguments["customer_id"],
            product_lines=arguments["product_lines"],
            total_amount=arguments["total_amount"]
        )
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    elif name == "list_invoices":
        result = list_invoices(arguments)
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    elif name == "record_payment":
        result = record_payment(
            invoice_id=arguments["invoice_id"],
            amount=arguments["amount"],
            payment_method=arguments.get("payment_method", "manual")
        )
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    elif name == "get_balance":
        result = get_account_balance(account_id=arguments["account_id"])
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    elif name == "test_connection":
        if odoo_client.connect_with_retry():
            result = {"success": True, "odoo_url": ODOO_URL, "database": ODOO_DB, "user": ODOO_USERNAME}
        else:
            result = {"success": False, "error": "Connection failed"}
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    else:
        return [TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]


async def main():
    logger.info("[START] Odoo Accounting MCP Server")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Odoo Accounting MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    parser.add_argument("--setup", action="store_true", help="Show setup instructions")
    args = parser.parse_args()

    if args.setup:
        print("=" * 60)
        print("ODOO ACCOUNTING MCP SERVER - SETUP")
        print("=" * 60)
        print()
        print("1. Install Odoo Community Edition:")
        print("   - Docker: docker-compose up -d (see docker-compose.yml)")
        print("   - Download: https://www.odoo.com/page/download")
        print()
        print("2. Install Accounting module in Odoo")
        print()
        print("3. Enable JSON-RPC:")
        print("   Settings > General Settings > Allow JSON-RPC access")
        print()
        print("4. Set environment variables in .env:")
        print("   ODOO_URL=http://localhost:8069")
        print("   ODOO_DB=odoo")
        print("   ODOO_USERNAME=admin")
        print("   ODOO_PASSWORD=admin")
        print()
        print("=" * 60)
    elif args.test:
        print("Odoo Accounting MCP Server - Test Mode")
        print(f"Odoo URL: {ODOO_URL}")
        print(f"Database: {ODOO_DB}")
        print(f"Username: {ODOO_USERNAME}")
        print(f"Max Retry Attempts: {MAX_RETRY_ATTEMPTS}")
        print(f"Available Tools: create_invoice, list_invoices, record_payment, get_balance, test_connection")
        print()
        print("Testing connection...")
        if odoo_client.connect_with_retry():
            print("✓ Connection successful!")
        else:
            print("✗ Connection failed")
    else:
        asyncio.run(main())
