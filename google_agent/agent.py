from google.adk.agents.llm_agent import Agent
from google.adk.tools.google_search_tool import google_search  # Ensure your ADK package path is correct

root_agent = Agent(
    model='gemini-2.5-flash',  # Note: Standard current model naming typically uses gemini-2.5-flash or gemini-2.0-flash depending on your SDK version
    name='root_agent',
    description='A helpful assistant that can search the web.',
    instruction=(
        'Answer user questions to the best of your knowledge '
        'and search the web for additional information if needed.'
    ),
    tools=[google_search],
)