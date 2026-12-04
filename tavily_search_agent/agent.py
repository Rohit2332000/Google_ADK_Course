from google.adk.agents.llm_agent import Agent
from google.adk.tools.langchain_tool import LangChainTool
from langchain_tavily import TavilySearchResults  # Usually TavilySearchResults depending on version


# Initialize Tavily search tool (typically TavilySearchResults for LangChain)
tavily_search = TavilySearchResults(
    max_results=5,
    topic="general"
)  

tavily_tool = LangChainTool(tool=tavily_search)

root_agent = Agent(
    model='gemini-2.5-flash',  # Adjust to your supported model identifier
    name='root_agent',
    description='A helpful assistant that can search the web.',
    instruction=(
        'Answer user questions to the best of your knowledge. '
        'Use the tavily search tool when you need current information '
        'or need to verify information.'
    ),
    tools=[tavily_tool],
)