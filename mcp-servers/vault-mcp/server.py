#!/usr/bin/env python3
"""
Vault MCP Server - Dedicated MCP server for vault file operations.

This server provides file management functionality:
- Move files between vault folders
- List folder contents
- Create new vault items

Usage:
    python mcp-servers/vault-mcp/server.py

MCP Tools:
    - move_file(file, destination)
    - list_folder(folder)
    - create_task(folder, title, content)
"""

import os
import sys
import asyncio
import argparse
import logging
import shutil
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# ============ CONFIGURATION ============
PROJECT_ROOT = Path(__file__).parent.parent.parent
VAULT_BASE = PROJECT_ROOT / "AI_Employee_Vault"

# Setup logging
logger = logging.getLogger("vault-mcp")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)]
)
server = Server("vault-mcp")
# =======================================


def move_file(file_path: str, destination: str) -> dict[str, Any]:
    """Move file to vault folder."""
    try:
        source = Path(file_path)
        if not source.is_absolute():
            source = Path.cwd() / source

        dest_dir = VAULT_BASE / destination
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_file = dest_dir / source.name

        if dest_file.exists():
            return {"success": False, "error": "Destination file exists"}

        shutil.move(str(source), str(dest_file))
        logger.info(f"FILE_MOVED | {source.name} -> {destination}/")

        return {
            "success": True,
            "from": str(source),
            "to": str(dest_file),
            "folder": destination
        }
    except Exception as e:
        logger.error(f"MOVE_FAILED | {e}")
        return {"success": False, "error": str(e)}


def list_folder(folder: str) -> dict[str, Any]:
    """List contents of a vault folder."""
    try:
        folder_path = VAULT_BASE / folder
        if not folder_path.exists():
            return {"success": False, "error": f"Folder not found: {folder}"}

        files = [f.name for f in folder_path.glob("*.md")] if folder_path.exists() else []

        return {
            "success": True,
            "folder": folder,
            "files": files,
            "count": len(files)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def create_task(folder: str, title: str, content: str) -> dict[str, Any]:
    """Create a new task file in vault."""
    try:
        dest_dir = VAULT_BASE / folder
        dest_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{title.replace(' ', '_')}.md"
        filepath = dest_dir / filename

        task_content = f"""# {title}

{content}

---
*Created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
"""

        filepath.write_text(task_content, encoding='utf-8')
        logger.info(f"TASK_CREATED | {folder} | {filename}")

        return {
            "success": True,
            "folder": folder,
            "file": str(filepath),
            "title": title
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="move_file",
            description="Move file to vault folder",
            inputSchema={
                "type": "object",
                "properties": {
                    "file": {"type": "string", "description": "Source file path"},
                    "destination": {"type": "string", "description": "Destination folder (Inbox, Needs_Action, Done)"}
                },
                "required": ["file", "destination"]
            }
        ),
        Tool(
            name="list_folder",
            description="List vault folder contents",
            inputSchema={
                "type": "object",
                "properties": {
                    "folder": {"type": "string", "description": "Folder name (Inbox, Needs_Action, Done)"}
                },
                "required": ["folder"]
            }
        ),
        Tool(
            name="create_task",
            description="Create new task file",
            inputSchema={
                "type": "object",
                "properties": {
                    "folder": {"type": "string", "description": "Target folder"},
                    "title": {"type": "string", "description": "Task title"},
                    "content": {"type": "string", "description": "Task content"}
                },
                "required": ["folder", "title", "content"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    if name == "move_file":
        result = move_file(
            file_path=arguments["file"],
            destination=arguments["destination"]
        )
        return [TextContent(type="text", text=str(result))]
    elif name == "list_folder":
        result = list_folder(folder=arguments["folder"])
        return [TextContent(type="text", text=str(result))]
    elif name == "create_task":
        result = create_task(
            folder=arguments["folder"],
            title=arguments["title"],
            content=arguments["content"]
        )
        return [TextContent(type="text", text=str(result))]
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    logger.info("Vault MCP Server Started")
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Vault MCP Server")
    parser.add_argument("--test", action="store_true", help="Test mode")
    args = parser.parse_args()

    if args.test:
        print("Vault MCP Server - Test Mode")
        print(f"Vault Base: {VAULT_BASE}")
        print(f"Available Tools: move_file, list_folder, create_task")
    else:
        asyncio.run(main())
