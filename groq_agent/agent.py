from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm

root_agent = LlmAgent(
    name="groq_agent",
    model=LiteLlm(
        model="groq/openai/gpt-oss-120b"
    ),
    instruction="""
    You are a helpful AI assistant.
    Answer questions accurately and clearly.
    """,
    description="An AI assistant powered by Groq."
)