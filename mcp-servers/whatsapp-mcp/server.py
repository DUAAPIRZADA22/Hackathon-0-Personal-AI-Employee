#!/usr/bin/env python3
"""
WhatsApp MCP Server - WhatsApp messaging via API.

This server provides WhatsApp functionality:
- Send text messages
- Get message status
- Get conversation history
- Generate activity summary

Requirements:
- WhatsApp Business API access
- Meta Developer Account
- WhatsApp Business Phone Number

API Docs: https://developers.facebook.com/docs/whatsapp/cloud-api

Usage:
    python mcp-servers/whatsapp-mcp/server.py

Configuration:
    Set WHATSAPP_PHONE_NUMBER_ID and WHATSAPP_ACCESS_TOKEN environment variables
"""

import os
import sys
import asyncio
import argparse
import logging
import requests
from datetime import datetime
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent.parent
WHATSAPP_LOG = PROJECT_ROOT / "logs" / "whatsapp.log"

PHONE_NUMBER_ID = os.environ.get("WHATSAPP_PHONE_NUMBER_ID")
ACCESS_TOKEN = os.environ.get("WHATSAPP_ACCESS_TOKEN")

# Setup logging
WHATSAPP_LOG.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(WHATSAPP_LOG, encoding='utf-8'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("whatsapp-mcp")
server = Server("whatsapp-mcp")
# =======================================


def send_whatsapp_message(to_number: str, content: str) -> dict[str, Any]:
    """Send a WhatsApp message."""
    if not PHONE_NUMBER_ID or not ACCESS_TOKEN:
        return {
            "success": False,
            "error": "WHATSAPP_PHONE_NUMBER_ID and WHATSAPP_ACCESS_TOKEN must be set"
        }

    try:
        url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"

        payload = {
            "messaging_product": "whatsapp",
            "to": to_number,
            "type": "text",
            "text": {"body": content}
        }

        headers = {
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }

        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code in [200, 201]:
            data = response.json()
            message_id = data.get("messages", [{}])[0].get("id")
            logger.info(f"WHATSAPP_SEND_SUCCESS | To: {to_number} | ID: {message_id}")
            return {
                "success": True,
                "message_id": message_id,
                "to": to_number
            }
        else:
            logger.error(f"WHATSAPP_SEND_FAILED | {response.status_code} | {response.text}")
            return {
                "success": False,
                "error": f"HTTP {response.status_code}: {response.text}"
            }

    except Exception as e:
        logger.error(f"WHATSAPP_ERROR | {e}")
        return {"success": False, "error": str(e)}


def get_message_status(message_id: str) -> dict[str, Any]:
    """Get status of a sent message."""
    if not ACCESS_TOKEN:
        return {"success": False, "error": "WHATSAPP_ACCESS_TOKEN not set"}

    try:
        url = f"https://graph.facebook.com/v18.0/{message_id}"

        headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}

        response = requests.get(url, headers=headers, timeout=30)

        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "message_id": message_id,
                "status": data.get("status", "unknown")
            }
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}

    except Exception as e:
        return {"success": False, "error": str(e)}


def get_activity_summary() -> dict[str, Any]:
    """Get WhatsApp activity summary from logs."""
    try:
        if not WHATSAPP_LOG.exists():
            return {
                "success": True,
                "messages_sent": 0,
                "recent_activity": []
            }

        content = WHATSAPP_LOG.read_text(encoding='utf-8')

        # Count successful sends
        messages_sent = content.count("WHATSAPP_SEND_SUCCESS")

        # Get recent activity
        recent_activity = []
        for line in content.split('\n')[-50:]:
            if "WHATSAPP_" in line:
                recent_activity.append(line.strip())

        return {
            "success": True,
            "messages_sent": messages_sent,
            "recent_activity": recent_activity[-10:],
            "log_file": str(WHATSAPP_LOG)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="send_message",
            description="Send a WhatsApp message to a phone number",
            inputSchema={
                "type": "object",
                "properties": {
                    "to_number": {
                        "type": "string",
                        "description": "Phone number with country code (e.g., 1234567890)"
                    },
                    "content": {
                        "type": "string",
                        "description": "Message content"
                    }
                },
                "required": ["to_number", "content"]
            }
        ),
        Tool(
            name="get_message_status",
            description="Get status of a sent WhatsApp message",
            inputSchema={
                "type": "object",
                "properties": {
                    "message_id": {
                        "type": "string",
                        "description": "WhatsApp message ID"
                    }
                },
                "required": ["message_id"]
            }
        ),
        Tool(
            name="get_activity_summary",
            description="Get WhatsApp activity summary from logs",
            inputSchema={"type": "object", "properties": {}}
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "send_message":
        result = send_whatsapp_message(
            to_number=arguments["to_number"],
            content=arguments["content"]
        )
        return [TextContent(type="text", text=str(result))]
    elif name == "get_message_status":
        result = get_message_status(message_id=arguments["message_id"])
        return [TextContent(type="text", text=str(result))]
    elif name == "get_activity_summary":
        result = get_activity_summary()
        return [TextContent(type="text", text=str(result))]
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    logger.info("WhatsApp MCP Server Started")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="WhatsApp MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    parser.add_argument("--setup", action="store_true", help="Show setup instructions")
    args = parser.parse_args()

    if args.setup:
        print("=" * 60)
        print("WHATSAPP MCP SERVER - SETUP")
        print("=" * 60)
        print()
        print("1. Create Meta Business Account:")
        print("   Go to: https://developers.facebook.com/apps")
        print("   Create a new app (Business type)")
        print()
        print("2. Add WhatsApp Product:")
        print("   - Select your app")
        print("   - Add Product: WhatsApp")
        print("   - Get Phone Number ID from WhatsApp section")
        print()
        print("3. Get Access Token:")
        print("   - WhatsApp > API Setup")
        print("   - Generate temporary access token")
        print()
        print("4. Set environment variables:")
        print("   WHATSAPP_PHONE_NUMBER_ID=your_phone_id")
        print("   WHATSAPP_ACCESS_TOKEN=your_access_token")
        print()
        print("5. Test your setup:")
        print("   python server.py --test")
        print()
        print("=" * 60)
    elif args.test:
        print("WhatsApp MCP Server - Test Mode")
        print(f"Phone Number ID: {'Set' if PHONE_NUMBER_ID else 'Missing'}")
        print(f"Access Token: {'Set' if ACCESS_TOKEN else 'Missing'}")
        print(f"Available Tools: send_message, get_message_status, get_activity_summary")
    else:
        asyncio.run(main())
