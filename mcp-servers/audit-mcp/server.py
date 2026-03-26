#!/usr/bin/env python3
"""
Audit MCP Server - Dedicated MCP server for audit logging and tracking.

This server provides audit functionality:
- Log audit events
- Get audit summary
- Search audit logs

Usage:
    python mcp-servers/audit-mcp/server.py

MCP Tools:
    - log_audit(event, category, details)
    - get_summary(period)
    - search_logs(query)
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
AUDIT_LOG = PROJECT_ROOT / "logs" / "audit.log"

# Setup logging
logger = logging.getLogger("audit-mcp")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(AUDIT_LOG, encoding='utf-8'),
        logging.StreamHandler(sys.stderr)
    ]
)
server = Server("audit-mcp")
# =======================================


def log_audit(event: str, category: str = "general", details: str = "") -> dict[str, Any]:
    """Log audit event."""
    try:
        AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{category.upper()}] {event}"
        if details:
            log_entry += f" | {details}"

        with open(AUDIT_LOG, 'a', encoding='utf-8') as f:
            f.write(log_entry + "\n")

        logger.info(f"AUDIT_LOGGED | {category} | {event}")
        return {
            "success": True,
            "timestamp": timestamp,
            "category": category,
            "event": event
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_summary(period: str = "all") -> dict[str, Any]:
    """Get audit summary for a time period."""
    try:
        if not AUDIT_LOG.exists():
            return {"success": False, "error": "No audit log found"}

        content = AUDIT_LOG.read_text(encoding='utf-8')

        # Simple summary by category
        categories = {}
        for line in content.split('\n'):
            if '[' in line and ']' in line:
                try:
                    category_start = line.find('[') + 1
                    category_end = line.find(']', category_start)
                    if category_start > 0 and category_end > 0:
                        category = line[category_start:category_end]
                        categories[category] = categories.get(category, 0) + 1
                except:
                    continue

        return {
            "success": True,
            "period": period,
            "categories": categories,
            "total_events": len([l for l in content.split('\n') if l.strip()])
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def search_logs(query: str) -> dict[str, Any]:
    """Search audit logs for query string."""
    try:
        if not AUDIT_LOG.exists():
            return {"success": False, "error": "No audit log found"}

        content = AUDIT_LOG.read_text(encoding='utf-8')
        results = []

        for line in content.split('\n'):
            if query.lower() in line.lower():
                results.append(line.strip())

        return {
            "success": True,
            "query": query,
            "matches": results,
            "count": len(results)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="log_audit",
            description="Log an audit event",
            inputSchema={
                "type": "object",
                "properties": {
                    "event": {"type": "string", "description": "Event description"},
                    "category": {"type": "string", "description": "Category (security, business, system)"},
                    "details": {"type": "string", "description": "Additional details"}
                },
                "required": ["event"]
            }
        ),
        Tool(
            name="get_summary",
            description="Get audit summary by category",
            inputSchema={
                "type": "object",
                "properties": {
                    "period": {"type": "string", "description": "Time period (all, today, week)"}
                },
                "required": ["period"]
            }
        ),
        Tool(
            name="search_logs",
            description="Search audit logs",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"}
                },
                "required": ["query"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "log_audit":
        result = log_audit(
            event=arguments["event"],
            category=arguments.get("category", "general"),
            details=arguments.get("details", "")
        )
        return [TextContent(type="text", text=str(result))]
    elif name == "get_summary":
        result = get_summary(period=arguments.get("period", "all"))
        return [TextContent(type="text", text=str(result))]
    elif name == "search_logs":
        result = search_logs(query=arguments["query"])
        return [TextContent(type="text", text=str(result))]
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    logger.info("Audit MCP Server Started")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    args = parser.parse_args()

    if args.test:
        print("Audit MCP Server - Test Mode")
        print(f"Audit Log: {AUDIT_LOG}")
        print(f"Available Tools: log_audit, get_summary, search_logs")
    else:
        asyncio.run(main())
