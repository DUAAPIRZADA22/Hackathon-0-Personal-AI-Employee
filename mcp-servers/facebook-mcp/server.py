#!/usr/bin/env python3
"""
Facebook MCP Server - Facebook posting via Graph API.

This server provides Facebook functionality:
- Post to Facebook page
- Get page insights
- Generate activity summary

Requirements:
- Facebook App ID and App Secret
- Page Access Token
- pages_manage_posts permission

API Docs: https://developers.facebook.com/docs/graph-api/

Usage:
    python mcp-servers/facebook-mcp/server.py

Configuration:
    Set FACEBOOK_APP_ID, FACEBOOK_APP_SECRET, FACEBOOK_PAGE_TOKEN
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
FB_LOG = PROJECT_ROOT / "logs" / "facebook.log"

APP_ID = os.environ.get("FACEBOOK_APP_ID")
APP_SECRET = os.environ.get("FACEBOOK_APP_SECRET")
PAGE_TOKEN = os.environ.get("FACEBOOK_PAGE_TOKEN")

# Setup logging
FB_LOG.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(FB_LOG, encoding='utf-8'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("facebook-mcp")
server = Server("facebook-mcp")
# =======================================


def post_to_facebook(content: str) -> dict[str, Any]:
    """Post content to Facebook page."""
    if not PAGE_TOKEN:
        return {"success": False, "error": "FACEBOOK_PAGE_TOKEN not set"}

    try:
        url = "https://graph.facebook.com/v21.0/me/feed"
        payload = {"message": content}

        headers = {"Authorization": f"Bearer {PAGE_TOKEN}"}

        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code == 200:
            logger.info(f"FACEBOOK_POST_SUCCESS | Content: {content[:50]}...")
            return {"success": True, "post_id": response.json().get("id")}
        else:
            logger.error(f"FACEBOOK_POST_FAILED | {response.status_code}")
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}

    except Exception as e:
        logger.error(f"FACEBOOK_ERROR | {e}")
        return {"success": False, "error": str(e)}


def get_page_insights(days: int = 7) -> dict[str, Any]:
    """Get Facebook page insights."""
    if not PAGE_TOKEN:
        return {"success": False, "error": "FACEBOOK_PAGE_TOKEN not set"}

    try:
        # Get page insights
        url = f"https://graph.facebook.com/v21.0/me/insights"
        params = {
            "metric": "page_impressions,page_post_engaged_users,page_post_impressions",
            "date_preset": f"last_{days}d"
        }

        headers = {"Authorization": f"Bearer {PAGE_TOKEN}"}

        response = requests.get(url, params=params, headers=headers, timeout=30)

        if response.status_code == 200:
            data = response.json()
            return {"success": True, "data": data}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}

    except Exception as e:
        return {"success": False, "error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="post_facebook",
            description="Post content to Facebook page",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {"type": "string", "description": "Post content"}
                },
                "required": ["content"]
            }
        ),
        Tool(
            name="get_insights",
            description="Get Facebook page insights",
            inputSchema={
                "type": "object",
                "properties": {
                    "days": {"type": "number", "description": "Days of insights (default: 7)"}
                },
                "required": []
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "post_facebook":
        result = post_to_facebook(content=arguments["content"])
        return [TextContent(type="text", text=str(result))]
    elif name == "get_insights":
        result = get_page_insights(days=arguments.get("days", 7))
        return [TextContent(type="text", text=str(result))]
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    logger.info("Facebook MCP Server Started")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Facebook MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    parser.add_argument("--setup", action="store_true", help="Show setup instructions")
    args = parser.parse_args()

    if args.setup:
        print("=" * 60)
        print("FACEBOOK MCP SERVER - SETUP")
        print("=" * 60)
        print()
        print("1. Create Facebook App:")
        print("   Go to: https://developers.facebook.com/apps")
        print("   Create app with 'pages_manage_posts' permission")
        print()
        print("2. Get Page Access Token:")
        print("   - Select your app > Tools > API Explorer")
        print("   - Select your page")
        print("   - Generate Page Access Token")
        print()
        print("3. Set environment variables:")
        print("   FACEBOOK_APP_ID=your_app_id")
        print("   FACEBOOK_APP_SECRET=your_app_secret")
        print("   FACEBOOK_PAGE_TOKEN=your_page_access_token")
        print()
        print("4. Install requirements:")
        print("   pip install requests")
        print()
        print("=" * 60)
    elif args.test:
        print("Facebook MCP Server - Test Mode")
        print(f"App ID: {'Set' if APP_ID else 'Missing'}")
        print(f"Page Token: {'Set' if PAGE_TOKEN else 'Missing'}")
        print(f"Available Tools: post_facebook, get_insights")
    else:
        asyncio.run(main())
