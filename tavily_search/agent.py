import os
from google.adk.agents.llm_agent import Agent
from google.adk.tools.langchain_tool import LangChainTool
from langchain_tavily import TavilySearch

# 1. Verify both API keys are loaded in your environment
assert os.getenv("GOOGLE_API_KEY"), "Missing GOOGLE_API_KEY"
assert os.getenv("TAVILY_API_KEY"), "Missing TAVILY_API_KEY"

# 2. Initialize TavilySearch (from langchain-tavily)
tavily_search = TavilySearch(
    max_results=5,
    topic="general",
)

# 3. Wrap with ADK's LangChainTool
tavily_tool = LangChainTool(tool=tavily_search)

root_agent = Agent(
    model="gemini-2.5-flash",
    name="root_agent",
    description="A helpful assistant that can search the web.",
    instruction=(
        "Answer user questions to the best of your knowledge. "
        "Use the tavily_search tool when you need current information or verification. "
        "After receiving search results from the tool, always summarize the findings "
        "into a clear, direct response for the user."
    ),
    tools=[tavily_tool],
)