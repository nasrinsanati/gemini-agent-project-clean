import os
import asyncio
import sqlite3
import time
from typing import Any, Dict, List, Optional, Literal

from dotenv import load_dotenv

# --- ADK Imports ---
from google.adk.agents import LlmAgent, Agent
from google.adk.models.google_llm import Gemini
from google.adk.sessions import InMemorySessionService, DatabaseSessionService
from google.adk.runners import Runner
from google.adk.tools.tool_context import ToolContext
from google.adk.code_executors import BuiltInCodeExecutor
from google.genai import types
from google.genai.errors import ClientError

# --- 1.2: Configure Gemini API Key ---
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError(
        "GOOGLE_API_KEY not found. Please ensure your .env file is in the project root and contains the key.")

os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

# --- 1.5: Configure Retry Options ---
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],
)

# --- Configuration Constants ---
APP_NAME = "default"
USER_ID = "default"
MODEL_NAME = "gemini-2.0-flash-lite-preview-02-05"


# --- 5.1: Custom Tools for Session State ---

def save_userinfo(
        tool_context: ToolContext, user_name: str, country: str
) -> Dict[str, Any]:
    """
    Tool to record and save user name and country in session state.
    Args:
        tool_context: The tool context for accessing state.
        user_name: The username to store in session state.
        country: The name of the user's country.
    """
    tool_context.state["user:name"] = user_name
    tool_context.state["user:country"] = country
    return {"status": "success", "message": f"User info saved: {user_name} from {country}"}


def retrieve_userinfo(tool_context: ToolContext) -> Dict[str, Any]:
    """
    Tool to retrieve user name and country from session state.
    Args:
        tool_context: The tool context for accessing state.
    """
    user_name = tool_context.state.get("user:name", "Username not found")
    country = tool_context.state.get("user:country", "Country not found")
    return {"status": "success", "user_name": user_name, "country": country}


# --- 1.4: Helper functions ---
async def run_session(
        runner_instance: Runner,
        user_queries: list[str] | str = None,
        session_name: str = "default",
):
    """
    Manages a complete conversation session with automatic rate limit handling.
    """
    print(f"\n ### Session: {session_name}")

    app_name = runner_instance.app_name
    session_service = runner_instance.session_service

    try:
        session = await session_service.create_session(
            app_name=app_name, user_id=USER_ID, session_id=session_name
        )
    except Exception:
        session = await session_service.get_session(
            app_name=app_name, user_id=USER_ID, session_id=session_name
        )

    if user_queries:
        if isinstance(user_queries, str):
            user_queries = [user_queries]

        for query_text in user_queries:
            print(f"\nUser > {query_text}")

            query_content = types.Content(
                role="user",
                parts=[types.Part(text=query_text)]
            )

            max_retries = 3
            for attempt in range(max_retries):
                try:
                    async for event in runner_instance.run_async(
                            new_message=query_content,
                            user_id=USER_ID,
                            session_id=session.id
                    ):
                        if event.content and event.content.parts:
                            part_text = event.content.parts[0].text
                            if part_text and part_text != "None":
                                print(f"{MODEL_NAME} > ", part_text)
                    break
                except ClientError as e:
                    if e.code == 429:
                        wait_time = 65
                        print(
                            f"\n⚠️ Rate Limit Hit (Attempt {attempt + 1}/{max_retries}). Waiting {wait_time} seconds...")
                        await asyncio.sleep(wait_time)
                    else:
                        raise e
    else:
        print("No queries!")


# --- 5.4: Session State Inspection Function ---
async def inspect_session_state(runner_instance: Runner, session_id: str):
    """Retrieves the session and prints its internal state dictionary."""
    print(f"\n--- Inspecting Session State for '{session_id}' ---")

    session = await runner_instance.session_service.get_session(
        app_name=runner_instance.app_name,
        user_id=USER_ID,
        session_id=session_id
    )

    if session:
        print("Session State Contents:")
        print(session.state)
    else:
        print(f"❌ Session '{session_id}' not found.")


# --- Cleanup Function ---
def cleanup_database():
    """Removes the local database file to ensure a clean slate for future runs."""
    if os.path.exists("my_agent_data.db"):
        try:
            os.remove("my_agent_data.db")
            print("\n✅ Cleaned up old database files (my_agent_data.db removed).")
        except OSError as e:
            print(f"\n⚠️ Could not remove database file: {e}")


# --- Main Execution Wrapper ---
async def run_tests():
    # Step 1: Create the Agent with Session State Tools
    root_agent = LlmAgent(
        model=Gemini(model=MODEL_NAME, retry_options=retry_config),
        name="text_chat_bot",
        description="""A text chatbot. 
        Tools for managing user context:
        * To record username and country when provided use `save_userinfo` tool. 
        * To fetch username and country when required use `retrieve_userinfo` tool.
        """,
        tools=[save_userinfo, retrieve_userinfo],
    )

    # Step 2: Set up session service and runner
    session_service = InMemorySessionService()

    runner = Runner(
        agent=root_agent,
        session_service=session_service,
        app_name=APP_NAME
    )

    print("✅ Agent with session state tools initialized!")

    # --- 5.3 Testing Session State in Action ---
    print("\n--- Starting State Demo Session ---")
    await run_session(
        runner,
        [
            "Hi there, how are you doing today? What is my name?",
            "My name is Sam. I'm from Poland.",
            "What is my name? Which country am I from?",
        ],
        "state-demo-session",
    )

    # --- 5.5 Session State Isolation Test ---
    print("\n--- Starting Isolation Test (New Session) ---")
    await run_session(
        runner,
        ["Hi there, how are you doing today? What is my name?"],
        "new-isolated-session",
    )

    # --- 5.6 Cross-Session State Sharing Inspection ---
    await inspect_session_state(runner, "new-isolated-session")


def main():
    # Robust execution loop
    max_retries = 3
    for attempt in range(max_retries):
        try:
            asyncio.run(run_tests())
            break
        except ClientError as e:
            if e.code == 429:
                print(f"\n⚠️ Rate Limit Hit (Attempt {attempt + 1}/{max_retries}). Waiting 60 seconds...")
                time.sleep(60)
            else:
                raise e

    # --- Cleanup at the end ---
    cleanup_database()


if __name__ == "__main__":
    main()