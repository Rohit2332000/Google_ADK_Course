
import os
from dotenv import load_dotenv

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StreamableHTTPServerParams,
)

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY is missing")

if not GITHUB_TOKEN:
    raise ValueError("GITHUB_TOKEN is missing")

# Configure Gemini
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

# GitHub MCP connection
github_mcp = McpToolset(
    connection_params=StreamableHTTPServerParams(
        url="https://api.githubcopilot.com/mcp/",
        headers={
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "X-MCP-Toolsets": "all",
            "X-MCP-Readonly": "true",
        },
    )
)

# Main GitHub Agent
root_agent = Agent(
    name="github_agent",
    model="gemini-3-flash-preview",
    description="AI GitHub assistant powered by Google Gemini and GitHub MCP.",
    instruction="""
    You are an intelligent GitHub assistant.

    Use GitHub MCP tools to:

    1. Search GitHub repositories.
    2. Get repository information.
    3. Read repository files.
    4. Search issues and pull requests.
    5. Explore branches and commits.
    6. Explain repository code and structure.

    Always use MCP tools for GitHub information.
    Never invent repository details.
    Ask for clarification when repository information is missing.
    You operate in read-only mode.
    """,
    tools=[github_mcp],
)
