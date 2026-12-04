
import os
from pathlib import Path

from dotenv import load_dotenv

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)

from mcp import StdioServerParameters


# --------------------------------------------------
# Environment Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

ENV_FILE = BASE_DIR / ".env"

load_dotenv(
    dotenv_path=ENV_FILE,
    override=True,
)

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

if not GITHUB_TOKEN:
    raise ValueError(
        f"GITHUB_TOKEN not found in {ENV_FILE}"
    )


# --------------------------------------------------
# Local Filesystem Configuration
# --------------------------------------------------

FILES_DIR = (BASE_DIR / "files").resolve()
FILES_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# Filesystem MCP Server
# --------------------------------------------------

filesystem_mcp = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="npx",
            args=[
                "-y",
                "@modelcontextprotocol/server-filesystem",
                str(FILES_DIR),
            ],
        )
    )
)


# --------------------------------------------------
# GitHub MCP Server
# --------------------------------------------------

github_mcp = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://api.githubcopilot.com/mcp/",
        headers={
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Accept": "application/json, text/event-stream",
            "X-MCP-Toolsets": "all",
        },
    )
)


# --------------------------------------------------
# Root Agent
# --------------------------------------------------

root_agent = Agent(
    name="github_publisher",
    model="gemini-3.8-flash",

    description=(
        "AI-powered GitHub publishing assistant "
        "with local filesystem access."
    ),

    instruction=f"""
You are an AI-powered GitHub Publisher Assistant.

You have access to:

1. Local Filesystem MCP Server
2. GitHub MCP Server

LOCAL FILESYSTEM:
- Your working directory is {FILES_DIR}.
- Always use absolute file paths.
- Read files before modifying them.
- Create, update, and organize project files.
- Never access files outside the permitted directory.

GITHUB OPERATIONS:
- List and search repositories.
- Inspect repository contents.
- Create repositories.
- Create and update files.
- Create branches and commits.
- Manage issues and pull requests.
- Verify the result of every write operation.

GENERAL RULES:
- Select the appropriate MCP tool for each operation.
- Never claim an operation succeeded without confirmation.
- Ask before destructive operations.
- Never expose API keys, tokens, or secrets.
- Explain errors clearly.
- Provide a concise summary of completed operations.
""",

    tools=[
        filesystem_mcp,
        github_mcp,
    ],
)
