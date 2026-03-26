#!/usr/bin/env python3
"""
Email MCP Server - Dedicated MCP server for email operations.

This server provides email functionality via SMTP:
- Send emails via Gmail
- Check email status
- Log email activities

Usage:
    python mcp-servers/email-mcp/server.py

MCP Tools:
    - send_email(to, subject, body)
    - check_status()
"""

import os
import sys
import smtplib
import asyncio
import argparse
import logging
from datetime import datetime
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent.parent
LOGS_DIR = PROJECT_ROOT / "logs"
EMAIL_LOG = LOGS_DIR / "email.log"

# Setup logging
LOGS_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(EMAIL_LOG, encoding='utf-8'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("email-mcp")

server = Server("email-mcp")
# =======================================


def send_email(to: str, subject: str, body: str) -> dict[str, Any]:
    """Send email via Gmail SMTP."""
    email_address = os.environ.get("EMAIL_ADDRESS")
    email_password = os.environ.get("EMAIL_PASSWORD")

    if not email_address or not email_password:
        return {"success": False, "error": "EMAIL_ADDRESS and EMAIL_PASSWORD required"}

    try:
        msg = MIMEMultipart()
        msg["From"] = email_address
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as smtp_server:
            smtp_server.starttls()
            smtp_server.login(email_address, email_password)
            smtp_server.send_message(msg)

        logger.info(f"EMAIL_SENT | To: {to}")
        return {"success": True, "to": to, "subject": subject}

    except Exception as e:
        logger.error(f"EMAIL_FAILED | {e}")
        return {"success": False, "error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="send_email",
            description="Send email via Gmail SMTP",
            inputSchema={
                "type": "object",
                "properties": {
                    "to": {"type": "string", "description": "Recipient email"},
                    "subject": {"type": "string", "description": "Email subject"},
                    "body": {"type": "string", "description": "Email body"}
                },
                "required": ["to", "subject", "body"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "send_email":
        result = send_email(
            to=arguments["to"],
            subject=arguments["subject"],
            body=arguments["body"]
        )
        return [TextContent(type="text", text=str(result))]
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    logger.info("Email MCP Server Started")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Email MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    args = parser.parse_args()

    if args.test:
        print("Email MCP Server - Test Mode")
        print(f"Environment: EMAIL_ADDRESS={'Set' if os.environ.get('EMAIL_ADDRESS') else 'Missing'}")
        print(f"Available Tools: send_email")
    else:
        asyncio.run(main())
