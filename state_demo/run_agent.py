
import asyncio

from dotenv import load_dotenv

load_dotenv("state_agent/.env")

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from state_agent.agent import root_agent

APP_NAME = "session_agent"
USER_ID = "Rohit"

# ---------------------------------------------------------------
# 1. SessionService: where sessions are stored
# ---------------------------------------------------------------
session_service = InMemorySessionService()

# ---------------------------------------------------------------
# 2. Runner: connects the agent to the session service
# ---------------------------------------------------------------
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service,
)

# ---------------------------------------------------------------
# 3. Create a session (one conversation)
# ---------------------------------------------------------------
def create_session():
    session = asyncio.run(
        session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            state={"student_name": "Rohit"}
        )
    )

    return session

# ---------------------------------------------------------------
# 4. Send one message to a session through the Runner
# ---------------------------------------------------------------
def ask(session_id: str, text: str, state_delta: dict | None = None):

    print(f"User: {text}")

    message = types.Content(
        role="user",
        parts=[types.Part(text=text)],
    )

    for event in runner.run(
        user_id=USER_ID,
        session_id=session_id,
        new_message=message,
        state_delta=state_delta,
    ):
        # Only process the final response
        if event.is_final_response():

            # Some events may not contain content
            if not event.content:
                continue

            # Some content may not contain parts
            if not event.content.parts:
                continue

            # Print available text parts
            for part in event.content.parts:
                if part.text:
                    print(f"Agent: {part.text}\n")



def show_state(session_id: str):
    session = asyncio.run(
        session_service.get_session(app_name=APP_NAME, user_id=USER_ID, session_id=session_id)
    )
    print(f"STATE: {session.state}\n")

# ---------------------------------------------------------------
# 5. Demo
# ---------------------------------------------------------------
chat_1 = create_session()

ask(chat_1.id, "Hi, I want to take GenAI course?")
ask(chat_1.id, "what is its fee")

show_state(chat_1.id)



ask(chat_1.id, "actually, change my course to Google ADK")
ask(chat_1.id, "What is its fee")

show_state(chat_1.id)