#!/usr/bin/env python3
"""
Twitter (X) MCP Server - Twitter posting via API v2.

This server provides Twitter functionality:
- Post to Twitter
- Get tweet metrics
- Get user activity
- Generate activity summary

Requirements:
- Twitter API Bearer Token
- Twitter Developer Account
- API v2 access

API Docs: https://developer.twitter.com/en/docs/twitter-api

Usage:
    python mcp-servers/twitter-mcp/server.py

Configuration:
    Set TWITTER_BEARER_TOKEN environment variable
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
TWITTER_LOG = PROJECT_ROOT / "logs" / "twitter.log"

BEARER_TOKEN = os.environ.get("TWITTER_BEARER_TOKEN")

# Setup logging
TWITTER_LOG.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(TWITTER_LOG, encoding='utf-8'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("twitter-mcp")
server = Server("twitter-mcp")
# =======================================


def post_tweet(content: str) -> dict[str, Any]:
    """Post content to Twitter."""
    if not BEARER_TOKEN:
        return {"success": False, "error": "TWITTER_BEARER_TOKEN not set"}

    try:
        url = "https://api.twitter.com/2/tweets"
        payload = {"text": content}

        headers = {
            "Authorization": f"Bearer {BEARER_TOKEN}",
            "Content-Type": "application/json"
        }

        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code in [200, 201]:
            data = response.json()
            tweet_id = data.get("data", {}).get("id")
            logger.info(f"TWITTER_POST_SUCCESS | Tweet ID: {tweet_id}")
            return {
                "success": True,
                "tweet_id": tweet_id,
                "tweet_url": f"https://twitter.com/i/status/{tweet_id}"
            }
        else:
            logger.error(f"TWITTER_POST_FAILED | {response.status_code}")
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}

    except Exception as e:
        logger.error(f"TWITTER_ERROR | {e}")
        return {"success": False, "error": str(e)}


def get_tweet_metrics(tweet_id: str) -> dict[str, Any]:
    """Get metrics for a specific tweet."""
    if not BEARER_TOKEN:
        return {"success": False, "error": "TWITTER_BEARER_TOKEN not set"}

    try:
        url = f"https://api.twitter.com/2/tweets/{tweet_id}?tweet.fields=public_metrics"

        headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}

        response = requests.get(url, headers=headers, timeout=30)

        if response.status_code == 200:
            data = response.json()
            metrics = data.get("data", {}).get("public_metrics", {})
            return {"success": True, "tweet_id": tweet_id, "metrics": metrics}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}

    except Exception as e:
        return {"success": False, "error": str(e)}


def get_user_activity() -> dict[str, Any]:
    """Get recent user activity/tweets."""
    if not BEARER_TOKEN:
        return {"success": False, "error": "TWITTER_BEARER_TOKEN not set"}

    try:
        # Get user's recent tweets
        url = "https://api.twitter.com/2/users/me?tweet.fields=created_at,public_metrics"

        headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}

        response = requests.get(url, headers=headers, timeout=30)

        if response.status_code == 200:
            data = response.json()
            return {"success": True, "data": data}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}

    except Exception as e:
        return {"success": False, "error": str(e)}


def get_activity_summary() -> dict[str, Any]:
    """Get Twitter activity summary from logs."""
    try:
        if not TWITTER_LOG.exists():
            return {"success": True, "tweets_posted": 0, "recent_activity": []}

        content = TWITTER_LOG.read_text(encoding='utf-8')

        # Count successful posts
        tweets_posted = content.count("TWITTER_POST_SUCCESS")

        # Get recent activity
        recent_activity = []
        for line in content.split('\n')[-50:]:  # Last 50 lines
            if "TWITTER_" in line:
                recent_activity.append(line.strip())

        return {
            "success": True,
            "tweets_posted": tweets_posted,
            "recent_activity": recent_activity[-10:],  # Last 10 entries
            "log_file": str(TWITTER_LOG)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="post_tweet",
            description="Post content to Twitter",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "Tweet content (max 280 characters)"
                    }
                },
                "required": ["content"]
            }
        ),
        Tool(
            name="get_metrics",
            description="Get metrics for a specific tweet",
            inputSchema={
                "type": "object",
                "properties": {
                    "tweet_id": {"type": "string", "description": "Tweet ID"}
                },
                "required": ["tweet_id"]
            }
        ),
        Tool(
            name="get_activity_summary",
            description="Get Twitter activity summary",
            inputSchema={"type": "object", "properties": {}}
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "post_tweet":
        result = post_tweet(content=arguments["content"])
        return [TextContent(type="text", text=str(result))]
    elif name == "get_metrics":
        result = get_tweet_metrics(tweet_id=arguments["tweet_id"])
        return [TextContent(type="text", text=str(result))]
    elif name == "get_activity_summary":
        result = get_activity_summary()
        return [TextContent(type="text", text=str(result))]
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    logger.info("Twitter MCP Server Started")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Twitter MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    parser.add_argument("--setup", action="store_true", help="Show setup instructions")
    args = parser.parse_args()

    if args.setup:
        print("=" * 60)
        print("TWITTER MCP SERVER - SETUP")
        print("=" * 60)
        print()
        print("1. Create Twitter Developer Account:")
        print("   Go to: https://developer.twitter.com/en/portal/dashboard")
        print("   Create a new app/project")
        print()
        print("2. Get Bearer Token:")
        print("   - Select your app")
        print("   - Go to Keys and Tokens")
        print("   - Generate Bearer Token")
        print()
        print("3. Set environment variable:")
        print("   TWITTER_BEARER_TOKEN=your_bearer_token_here")
        print()
        print("4. Install requirements:")
        print("   pip install requests")
        print()
        print("=" * 60)
    elif args.test:
        print("Twitter MCP Server - Test Mode")
        print(f"Bearer Token: {'Set' if BEARER_TOKEN else 'Missing'}")
        print(f"Available Tools: post_tweet, get_metrics, get_activity_summary")
    else:
        asyncio.run(main())
