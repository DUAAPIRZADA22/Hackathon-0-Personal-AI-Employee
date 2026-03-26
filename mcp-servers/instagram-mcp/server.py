#!/usr/bin/env python3
"""
Instagram MCP Server - Instagram posting via Facebook Graph API.

This server provides Instagram functionality:
- Post to Instagram (requires Facebook app review for publishing)
- Get Instagram insights
- Get user media
- Generate activity summary

Requirements:
- Facebook App with Instagram Basic Display
- Instagram User ID
- Instagram Access Token
- Instagram Graph API permissions

API Docs: https://developers.facebook.com/docs/instagram-api

Usage:
    python mcp-servers/instagram-mcp/server.py

Configuration:
    Set INSTAGRAM_USER_ID, INSTAGRAM_ACCESS_TOKEN environment variables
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
INSTAGRAM_LOG = PROJECT_ROOT / "logs" / "instagram.log"

INSTAGRAM_USER_ID = os.environ.get("INSTAGRAM_USER_ID")
INSTAGRAM_ACCESS_TOKEN = os.environ.get("INSTAGRAM_ACCESS_TOKEN")

# Setup logging
INSTAGRAM_LOG.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(INSTAGRAM_LOG, encoding='utf-8'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("instagram-mcp")
server = Server("instagram-mcp")
# =======================================


def get_user_media() -> dict[str, Any]:
    """Get user's Instagram media."""
    if not INSTAGRAM_USER_ID or not INSTAGRAM_ACCESS_TOKEN:
        return {"success": False, "error": "INSTAGRAM_USER_ID or INSTAGRAM_ACCESS_TOKEN not set"}

    try:
        url = f"https://graph.instagram.com/{INSTAGRAM_USER_ID}/media"
        params = {
            "fields": "id,caption,media_type,media_url,permalink,timestamp",
            "access_token": INSTAGRAM_ACCESS_TOKEN
        }

        response = requests.get(url, params=params, timeout=30)

        if response.status_code == 200:
            data = response.json()
            logger.info(f"INSTAGRAM_MEDIA_FETCHED | Count: {len(data.get('data', []))}")
            return {"success": True, "media": data.get("data", [])}
        else:
            logger.error(f"INSTAGRAM_FETCH_FAILED | {response.status_code}")
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}

    except Exception as e:
        logger.error(f"INSTAGRAM_ERROR | {e}")
        return {"success": False, "error": str(e)}


def get_insights() -> dict[str, Any]:
    """Get Instagram account insights."""
    if not INSTAGRAM_USER_ID or not INSTAGRAM_ACCESS_TOKEN:
        return {"success": False, "error": "INSTAGRAM_USER_ID or INSTAGRAM_ACCESS_TOKEN not set"}

    try:
        url = f"https://graph.instagram.com/{INSTAGRAM_USER_ID}/insights"
        params = {
            "metric": "impressions,reach,profile_views",
            "period": "day",
            "access_token": INSTAGRAM_ACCESS_TOKEN
        }

        response = requests.get(url, params=params, timeout=30)

        if response.status_code == 200:
            data = response.json()
            return {"success": True, "insights": data.get("data", [])}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}

    except Exception as e:
        return {"success": False, "error": str(e)}


def create_container(image_url: str, caption: str = "") -> dict[str, Any]:
    """Create a media container for Instagram publishing."""
    if not INSTAGRAM_USER_ID or not INSTAGRAM_ACCESS_TOKEN:
        return {"success": False, "error": "INSTAGRAM_USER_ID or INSTAGRAM_ACCESS_TOKEN not set"}

    try:
        url = f"https://graph.instagram.com/{INSTAGRAM_USER_ID}/media"
        params = {
            "image_url": image_url,
            "caption": caption,
            "access_token": INSTAGRAM_ACCESS_TOKEN
        }

        response = requests.post(url, params=params, timeout=30)

        if response.status_code in [200, 201]:
            data = response.json()
            container_id = data.get("id")
            logger.info(f"INSTAGRAM_CONTAINER_CREATED | ID: {container_id}")
            return {"success": True, "container_id": container_id}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}

    except Exception as e:
        return {"success": False, "error": str(e)}


def publish_container(container_id: str) -> dict[str, Any]:
    """Publish a media container to Instagram."""
    if not INSTAGRAM_USER_ID or not INSTAGRAM_ACCESS_TOKEN:
        return {"success": False, "error": "INSTAGRAM_USER_ID or INSTAGRAM_ACCESS_TOKEN not set"}

    try:
        url = f"https://graph.instagram.com/{INSTAGRAM_USER_ID}/media_publish"
        params = {
            "creation_id": container_id,
            "access_token": INSTAGRAM_ACCESS_TOKEN
        }

        response = requests.post(url, params=params, timeout=30)

        if response.status_code in [200, 201]:
            data = response.json()
            logger.info(f"INSTAGRAM_PUBLISHED | Container: {container_id}")
            return {"success": True, "media_id": data.get("id")}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}

    except Exception as e:
        return {"success": False, "error": str(e)}


def get_activity_summary() -> dict[str, Any]:
    """Get Instagram activity summary from logs."""
    try:
        if not INSTAGRAM_LOG.exists():
            return {"success": True, "actions": 0, "recent_activity": []}

        content = INSTAGRAM_LOG.read_text(encoding='utf-8')

        # Count actions
        actions = content.count("INSTAGRAM_")

        # Get recent activity
        recent_activity = []
        for line in content.split('\n')[-50:]:
            if "INSTAGRAM_" in line:
                recent_activity.append(line.strip())

        return {
            "success": True,
            "actions": actions,
            "recent_activity": recent_activity[-10:],
            "log_file": str(INSTAGRAM_LOG)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_media",
            description="Get Instagram user media",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="get_insights",
            description="Get Instagram account insights",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="create_container",
            description="Create media container for publishing (requires image URL)",
            inputSchema={
                "type": "object",
                "properties": {
                    "image_url": {"type": "string", "description": "Public URL of image"},
                    "caption": {"type": "string", "description": "Caption for the post"}
                },
                "required": ["image_url"]
            }
        ),
        Tool(
            name="publish_container",
            description="Publish a media container to Instagram",
            inputSchema={
                "type": "object",
                "properties": {
                    "container_id": {"type": "string", "description": "Container ID from create_container"}
                },
                "required": ["container_id"]
            }
        ),
        Tool(
            name="get_activity_summary",
            description="Get Instagram activity summary",
            inputSchema={"type": "object", "properties": {}}
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "get_media":
        result = get_user_media()
        return [TextContent(type="text", text=str(result))]
    elif name == "get_insights":
        result = get_insights()
        return [TextContent(type="text", text=str(result))]
    elif name == "create_container":
        result = create_container(
            image_url=arguments["image_url"],
            caption=arguments.get("caption", "")
        )
        return [TextContent(type="text", text=str(result))]
    elif name == "publish_container":
        result = publish_container(container_id=arguments["container_id"])
        return [TextContent(type="text", text=str(result))]
    elif name == "get_activity_summary":
        result = get_activity_summary()
        return [TextContent(type="text", text=str(result))]
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    logger.info("Instagram MCP Server Started")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Instagram MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    parser.add_argument("--setup", action="store_true", help="Show setup instructions")
    args = parser.parse_args()

    if args.setup:
        print("=" * 60)
        print("INSTAGRAM MCP SERVER - SETUP")
        print("=" * 60)
        print()
        print("1. Create Facebook App:")
        print("   Go to: https://developers.facebook.com/apps")
        print("   Create app with 'Instagram Basic Display' product")
        print()
        print("2. Add Instagram Test User:")
        print("   - Products > Instagram > Basic Display")
        print("   - Add Tester (your Instagram account)")
        print("   - Accept invite in Instagram settings")
        print()
        print("3. Get User ID and Access Token:")
        print("   - Products > Instagram > Basic Display")
        print("   - Generate User Access Token")
        print("   - Note your Instagram User ID")
        print()
        print("4. For Publishing (requires review):")
        print("   - Add 'Instagram Graph API' product")
        print("   - Request permissions: content_publish, instagram_content_publish")
        print("   - Submit for app review")
        print()
        print("5. Set environment variables:")
        print("   INSTAGRAM_USER_ID=your_instagram_user_id")
        print("   INSTAGRAM_ACCESS_TOKEN=your_access_token")
        print()
        print("=" * 60)
    elif args.test:
        print("Instagram MCP Server - Test Mode")
        print(f"User ID: {'Set' if INSTAGRAM_USER_ID else 'Missing'}")
        print(f"Access Token: {'Set' if INSTAGRAM_ACCESS_TOKEN else 'Missing'}")
        print("Available Tools: get_media, get_insights, create_container, publish_container, get_activity_summary")
    else:
        asyncio.run(main())
