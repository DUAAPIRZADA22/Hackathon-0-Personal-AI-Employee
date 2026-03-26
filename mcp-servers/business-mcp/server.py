#!/usr/bin/env python3
"""
Business MCP Server - Production-ready MCP server for business operations.

This server provides tools for:
- Sending emails via Gmail SMTP
- Posting to LinkedIn via Playwright
- Logging business activities

Usage:
    python mcp-servers/business-mcp/server.py

MCP Client Configuration:
    {
      "mcpServers": {
        "business": {
          "command": "python",
          "args": ["mcp-servers/business-mcp/server.py"]
        }
      }
    }
"""

import os
import sys
import smtplib
import logging
import asyncio
import argparse
from datetime import datetime
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Any

# MCP imports
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# ============ CONFIGURATION ============
# Get project root (bronze-tier folder)
PROJECT_ROOT = Path(__file__).parent.parent.parent
LOGS_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Logs"
BUSINESS_LOG = LOGS_DIR / "business.log"

# Load .env file
ENV_FILE = PROJECT_ROOT / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Ensure logs directory exists
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(BUSINESS_LOG, encoding='utf-8'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("business-mcp")

# Create MCP server
server = Server("business-mcp")
# =======================================


def log_activity(message: str) -> dict[str, Any]:
    """
    Log a business activity message to the business log file.

    Args:
        message: The message to log

    Returns:
        Success response with timestamp
    """
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"

        with open(BUSINESS_LOG, 'a', encoding='utf-8') as f:
            f.write(log_entry)

        logger.info(f"Activity logged: {message}")

        return {
            "success": True,
            "timestamp": timestamp,
            "message": message,
            "log_file": str(BUSINESS_LOG)
        }
    except Exception as e:
        logger.error(f"Failed to log activity: {e}")
        return {
            "success": False,
            "error": str(e)
        }


def send_email(to: str, subject: str, body: str) -> dict[str, Any]:
    """
    Send an email via Gmail SMTP with TLS authentication.

    Args:
        to: Recipient email address
        subject: Email subject line
        body: Email body content (plain text)

    Returns:
        Success/failure response
    """
    email_address = os.environ.get("EMAIL_ADDRESS")
    email_password = os.environ.get("EMAIL_PASSWORD")

    if not email_address or not email_password:
        error = "EMAIL_ADDRESS and EMAIL_PASSWORD environment variables required"
        logger.error(error)
        return {
            "success": False,
            "error": error
        }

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

        logger.info(f"Email sent to {to}")
        log_activity(f"EMAIL_SENT | To: {to} | Subject: {subject}")

        return {
            "success": True,
            "to": to,
            "subject": subject,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    except smtplib.SMTPAuthenticationError as e:
        error = "Authentication failed - check EMAIL_ADDRESS and EMAIL_PASSWORD"
        logger.error(f"SMTP Authentication Error: {e}")
        return {
            "success": False,
            "error": error
        }
    except smtplib.SMTPException as e:
        logger.error(f"SMTP Error: {e}")
        return {
            "success": False,
            "error": f"SMTP error: {str(e)}"
        }
    except Exception as e:
        logger.error(f"Email Error: {e}")
        return {
            "success": False,
            "error": str(e)
        }


def post_linkedin(content: str) -> dict[str, Any]:
    """
    Create a LinkedIn text post using Playwright browser automation.

    Note: LinkedIn may block automated browsers. For production,
    consider using the LinkedIn API or content generator for manual posting.

    Args:
        content: Post content (text only)

    Returns:
        Success/failure response
    """
    from playwright.sync_api import sync_playwright

    email = os.environ.get("LINKEDIN_EMAIL")
    password = os.environ.get("LINKEDIN_PASSWORD")

    if not email or not password:
        error = "LINKEDIN_EMAIL and LINKEDIN_PASSWORD environment variables required"
        logger.error(error)
        return {
            "success": False,
            "error": error
        }

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=500)
            context = browser.new_context()
            page = context.new_page()

            logger.info("Navigating to LinkedIn login...")
            page.goto("https://www.linkedin.com/login", timeout=60000)

            # Login
            page.fill('input[name="session_key"]', email)
            page.fill('input[name="session_password"]', password)
            page.click('button[type="submit"]')

            # Wait for navigation
            page.wait_for_load_state("networkidle", timeout=30000)

            # Check for verification
            if page.url.startswith("https://www.linkedin.com/checkpoint/"):
                browser.close()
                error = "Additional verification required - please login manually once"
                logger.error(error)
                return {
                    "success": False,
                    "error": error
                }

            # Navigate to feed
            page.goto("https://www.linkedin.com/feed/")
            page.wait_for_load_state("networkidle", timeout=30000)

            # Click post button (try multiple selectors)
            try:
                page.click('button[aria*="Start a post"]', timeout=10000)
            except:
                page.click('div.share-box-feed-entry__trigger', timeout=10000)

            # Wait for editor
            page.wait_for_selector('div[contenteditable="true"]', timeout=10000)

            # Fill content
            content_box = page.locator('div[contenteditable="true"]').first
            content_box.fill(content)
            page.wait_for_timeout(1000)

            # Click post button
            post_button = page.locator('button:has-text("Post")').last
            post_button.click()

            # Wait for completion
            page.wait_for_load_state("networkidle", timeout=15000)
            page.wait_for_timeout(2000)

            browser.close()

            logger.info("LinkedIn post published successfully")
            log_activity(f"LINKEDIN_POST | Content: {content[:50]}...")

            return {
                "success": True,
                "content": content,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

    except Exception as e:
        logger.error(f"LinkedIn Error: {e}")
        return {
            "success": False,
            "error": f"{type(e).__name__}: {str(e)}",
            "note": "LinkedIn may block automation. Consider using LinkedIn API or manual posting."
        }


# ============ MCP TOOLS REGISTRATION ============

@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools."""
    return [
        Tool(
            name="send_email",
            description="Send an email via Gmail SMTP",
            inputSchema={
                "type": "object",
                "properties": {
                    "to": {
                        "type": "string",
                        "description": "Recipient email address"
                    },
                    "subject": {
                        "type": "string",
                        "description": "Email subject line"
                    },
                    "body": {
                        "type": "string",
                        "description": "Email body content (plain text)"
                    }
                },
                "required": ["to", "subject", "body"]
            }
        ),
        Tool(
            name="post_linkedin",
            description="Create a LinkedIn text post (may be blocked by LinkedIn - use API for production)",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "Post content (text only, no images)"
                    }
                },
                "required": ["content"]
            }
        ),
        Tool(
            name="log_activity",
            description="Log a business activity message",
            inputSchema={
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "Activity message to log"
                    }
                },
                "required": ["message"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "send_email":
            result = send_email(
                to=arguments.get("to"),
                subject=arguments.get("subject"),
                body=arguments.get("body")
            )
            return [TextContent(
                type="text",
                text=str(result)
            )]

        elif name == "post_linkedin":
            result = post_linkedin(
                content=arguments.get("content")
            )
            return [TextContent(
                type="text",
                text=str(result)
            )]

        elif name == "log_activity":
            result = log_activity(
                message=arguments.get("message")
            )
            return [TextContent(
                type="text",
                text=str(result)
            )]

        else:
            return [TextContent(
                type="text",
                text=f"Unknown tool: {name}"
            )]

    except Exception as e:
        logger.error(f"Tool call error: {e}")
        return [TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )]


# ============ MAIN ENTRY POINT ============

async def main():
    """Main entry point for MCP server."""
    logger.info("=" * 50)
    logger.info("Business MCP Server Starting")
    logger.info(f"Logs: {BUSINESS_LOG}")
    logger.info("=" * 50)

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Business MCP Server")
    parser.add_argument("--test", action="store_true", help="Run in test mode")
    args = parser.parse_args()

    if args.test:
        # Test mode: verify setup
        print("=" * 50)
        print("Business MCP Server - Test Mode")
        print("=" * 50)
        print()
        print("Environment Variables:")
        print(f"  EMAIL_ADDRESS: {'[OK] Set' if os.environ.get('EMAIL_ADDRESS') else '[X] Missing'}")
        print(f"  EMAIL_PASSWORD: {'[OK] Set' if os.environ.get('EMAIL_PASSWORD') else '[X] Missing'}")
        print(f"  LINKEDIN_EMAIL: {'[OK] Set' if os.environ.get('LINKEDIN_EMAIL') else '[X] Missing'}")
        print(f"  LINKEDIN_PASSWORD: {'[OK] Set' if os.environ.get('LINKEDIN_PASSWORD') else '[X] Missing'}")
        print()
        print(f"Log Directory: {LOGS_DIR}")
        print(f"Business Log: {BUSINESS_LOG}")
        print()
        print("Available Tools:")
        print("  1. send_email(to, subject, body)")
        print("  2. post_linkedin(content)")
        print("  3. log_activity(message)")
        print()
        print("=" * 50)
    else:
        # Run MCP server
        asyncio.run(main())
