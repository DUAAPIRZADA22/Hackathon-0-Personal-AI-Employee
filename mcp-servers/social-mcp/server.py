#!/usr/bin/env python3
"""
Social Media MCP Server - Dedicated MCP server for social media operations.

This server provides social media functionality:
- LinkedIn posting
- Content generation
- Activity summaries

Usage:
    python mcp-servers/social-mcp/server.py

MCP Tools:
    - post_linkedin(content)
    - generate_post(topic, platform)
    - get_activity_summary()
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
LOGS_DIR = PROJECT_ROOT / "logs"
SOCIAL_LOG = LOGS_DIR / "social.log"

# Setup logging
LOGS_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(SOCIAL_LOG, encoding='utf-8'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger("social-mcp")

server = Server("social-mcp")
# =======================================


def generate_post_content(topic: str, platform: str = "linkedin") -> dict[str, Any]:
    """Generate social media post content."""
    templates = {
        "ai": """AI Automation in action! Just deployed a system that handles tasks, sends emails, and manages workflows autonomously.

The future is automated. Are you ready?

#AI #Automation #Technology""",
        "productivity": """5 productivity hacks that changed my life:

1. Time-blocking for deep work
2. Automated task tracking
3. AI-powered content creation
4. Email filtering and automation
5. Weekly review sessions

Small improvements = Big results

#Productivity #WorkSmarter #Efficiency""",
        "tech": """Built a full-stack AI Employee today.

Features:
- File watching
- Task planning
- Email automation
- LinkedIn content
- Accounting & reporting
- Error recovery

All in Python. All automated.

#Tech #Python #AI #Automation"""
    }

    content = templates.get(topic.lower(), templates["ai"])
    logger.info(f"POST_GENERATED | {platform} | {topic}")

    return {
        "success": True,
        "platform": platform,
        "topic": topic,
        "content": content
    }


def save_post(content: str, platform: str) -> dict[str, Any]:
    """Save post content to file."""
    try:
        posts_dir = PROJECT_ROOT / "AI_Employee_Vault" / "Social"
        posts_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{platform}_{timestamp}.txt"
        filepath = posts_dir / filename

        filepath.write_text(content, encoding='utf-8')
        logger.info(f"POST_SAVED | {platform} | {filename}")

        return {
            "success": True,
            "file": str(filepath),
            "content": content
        }
    except Exception as e:
        logger.error(f"POST_SAVE_FAILED | {e}")
        return {"success": False, "error": str(e)}


def get_activity_summary() -> dict[str, Any]:
    """Get social media activity summary."""
    try:
        social_log = LOGS_DIR / "social.log"
        posts_dir = PROJECT_ROOT / "AI_Employee_Vault" / "Social"

        linkedin_posts = 0
        if posts_dir.exists():
            linkedin_posts = len(list(posts_dir.glob("LinkedIn_*.txt")))

        recent_activity = []
        if social_log.exists():
            content = social_log.read_text(encoding='utf-8')[-500:]
            recent_activity = [line for line in content.split('\n') if 'POST_' in line]

        return {
            "success": True,
            "linkedin_posts": linkedin_posts,
            "recent_activity_count": len(recent_activity),
            "log_file": str(social_log)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="generate_post",
            description="Generate social media post content",
            inputSchema={
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "Post topic (ai, productivity, tech)"},
                    "platform": {"type": "string", "description": "Platform (linkedin, facebook, twitter)"}
                },
                "required": ["topic"]
            }
        ),
        Tool(
            name="save_post",
            description="Save post content to file",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {"type": "string", "description": "Post content"},
                    "platform": {"type": "string", "description": "Platform name"}
                },
                "required": ["content", "platform"]
            }
        ),
        Tool(
            name="get_activity_summary",
            description="Get social media activity summary",
            inputSchema={"type": "object", "properties": {}}
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "generate_post":
        result = generate_post_content(
            topic=arguments["topic"],
            platform=arguments.get("platform", "linkedin")
        )
        return [TextContent(type="text", text=str(result))]
    elif name == "save_post":
        result = save_post(
            content=arguments["content"],
            platform=arguments["platform"]
        )
        return [TextContent(type="text", text=str(result))]
    elif name == "get_activity_summary":
        result = get_activity_summary()
        return [TextContent(type="text", text=str(result))]
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    logger.info("Social Media MCP Server Started")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Social Media MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    args = parser.parse_args()

    if args.test:
        print("Social Media MCP Server - Test Mode")
        print(f"Available Tools: generate_post, save_post, get_activity_summary")
    else:
        asyncio.run(main())
