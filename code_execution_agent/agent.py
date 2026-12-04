from google.adk.agents.llm_agent import Agent
from google.adk.code_executors import BuiltInCodeExecutor  # Corrected spelling


root_agent = Agent(
    model='gemini-2.5-flash',  # Ensure this matches your supported model tag
    name='root_agent',
    description='A helpful assistant that can execute code and answer questions.',
    instruction=(
        'Answer user questions to the best of your knowledge. '
        'When a question involves calculations, data analysis, or anything '
        'that benefits from running code, write python and execute it '
        'then explain the result.'
    ),
    code_executor=BuiltInCodeExecutor(),
)