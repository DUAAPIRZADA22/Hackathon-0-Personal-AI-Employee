#!/usr/bin/env python3
"""
Approval MCP Server - Dedicated MCP server for human approval workflow.

This server provides approval functionality:
- Create approval requests
- Check approval status
- List pending approvals

Usage:
    python mcp-servers/approval-mcp/server.py

MCP Tools:
    - request_approval(action, description)
    - check_status(request_id)
    - list_pending()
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
APPROVAL_DIR = PROJECT_ROOT / "AI_Employee_Vault" / "Needs_Approval"

# Setup logging
logger = logging.getLogger("approval-mcp")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)]
)
server = Server("approval-mcp")
# =======================================


def request_approval(action: str, description: str) -> dict[str, Any]:
    """Create human approval request."""
    try:
        APPROVAL_DIR.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        request_id = f"approval_{timestamp}"
        filename = f"{request_id}.md"
        filepath = APPROVAL_DIR / filename

        content = f"""# Approval Request

## Action
{action}

## Description
{description}

---
*Request ID: {request_id}*
*Created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
*Status: PENDING*

---
## Decision Required

Review the action above and update Status:
- To APPROVE: Change Status to: APPROVED
- To DENY: Change Status to: DENIED

---
*System will wait for your decision.*
"""

        filepath.write_text(content, encoding='utf-8')
        logger.info(f"APPROVAL_CREATED | {request_id}")

        return {
            "success": True,
            "request_id": request_id,
            "file": str(filepath),
            "status": "PENDING"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def check_status(request_id: str) -> dict[str, Any]:
    """Check approval request status."""
    try:
        approval_file = APPROVAL_DIR / f"{request_id}.md"
        if not approval_file.exists():
            return {"success": False, "error": "Request not found"}

        content = approval_file.read_text(encoding='utf-8')

        if "Status: APPROVED" in content:
            return {"success": True, "request_id": request_id, "status": "APPROVED"}
        elif "Status: DENIED" in content:
            return {"success": True, "request_id": request_id, "status": "DENIED"}
        else:
            return {"success": True, "request_id": request_id, "status": "PENDING"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def list_pending() -> dict[str, Any]:
    """List all pending approvals."""
    try:
        if not APPROVAL_DIR.exists():
            return {"success": True, "pending": [], "count": 0}

        approvals = []
        for f in APPROVAL_DIR.glob("*.md"):
            content = f.read_text(encoding='utf-8')
            if "Status: PENDING" in content:
                approvals.append(f.stem)

        return {
            "success": True,
            "pending": approvals,
            "count": len(approvals)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="request_approval",
            description="Create human approval request",
            inputSchema={
                "type": "object",
                "properties": {
                    "action": {"type": "string", "description": "Action requiring approval"},
                    "description": {"type": "string", "description": "Detailed description"}
                },
                "required": ["action", "description"]
            }
        ),
        Tool(
            name="check_status",
            description="Check approval request status",
            inputSchema={
                "type": "object",
                "properties": {
                    "request_id": {"type": "string", "description": "Request ID"}
                },
                "required": ["request_id"]
            }
        ),
        Tool(
            name="list_pending",
            description="List all pending approvals",
            inputSchema={"type": "object", "properties": {}}
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "request_approval":
        result = request_approval(
            action=arguments["action"],
            description=arguments["description"]
        )
        return [TextContent(type="text", text=str(result))]
    elif name == "check_status":
        result = check_status(request_id=arguments["request_id"])
        return [TextContent(type="text", text=str(result))]
    elif name == "list_pending":
        result = list_pending()
        return [TextContent(type="text", text=str(result))]
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    logger.info("Approval MCP Server Started")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Approval MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    args = parser.parse_args()

    if args.test:
        print("Approval MCP Server - Test Mode")
        print(f"Approval Directory: {APPROVAL_DIR}")
        print(f"Available Tools: request_approval, check_status, list_pending")
    else:
        asyncio.run(main())
