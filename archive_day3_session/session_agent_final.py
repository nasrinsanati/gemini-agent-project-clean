# session_agent_final.py
# DESCRIPTION: A robust, stateful agent demonstrating Database Persistence,
# Context Compaction, and Manual State Management tools.
# Includes automatic rate-limit handling for the Gemini API.

import os
import asyncio
import sqlite3
import time
from typing import Any, Dict, List, Optional, Literal

from dotenv import load_dotenv

# ADK Imports
from google.adk.agents import LlmAgent, Agent
from google.adk.apps.app import App, EventsCompactionConfig
from google.adk.models.google_llm import Gemini
from google.adk.sessions import DatabaseSessionService
from google.adk.runners import Runner, InMemoryRunner
from google.adk.tools.tool_context import ToolContext
from google.adk.code_executors import BuiltInCodeExecutor
from google.adk.events import Event
from google.genai import types
from google.genai.errors import ClientError

# --- Configuration ---
APP_NAME = "session_management_demo"
USER_ID = "default_user"
MODEL_NAME = "gemini-2.0-flash-lite-preview-02-05"
DB_PATH = "my_agent_data.db"

# --- Setup ---
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found in .env file.")
os.environ["GOOGLE_API_KEY"] = api_key

retry_config = types.HttpRetryOptions(
    attempts=5, exp_base=7, initial_delay=1, http_status_codes=[429, 500, 503, 504]
)


# --- Custom State Tools (Section 5 functionality) ---
def save_userinfo(tool_context: ToolContext, user_name: str, country: str) -> Dict[str, Any]:
    """Tool to save user details to the persistent session state."""
    tool_context.state["user:name"] = user_name
    tool_context.state["user:country"] = country
    return {"status": "success", "message": f"User info saved: {user_name} from {country}"}


def retrieve_userinfo(tool_context: ToolContext) -> Dict[str, Any]:
    """Tool to retrieve user details from the persistent session state."""
    user_name = tool_context.state.get("user:name", "Username not found")
    country = tool_context.state.get("user:country", "Country not found")
    return {"status": "success", "user_name": user_name, "country": country}


# --- Helper Functions ---
async def run_session(runner_instance: Runner, user_queries: list[str] | str = None, session_name: str = "default"):
    """
    Executes a conversation session. Handles 429 Rate Limits automatically.
    """
    print(f"\n ### Session: {session_name}")

    # Session Management (Section 3 functionality)
    try:
        session = await runner_instance.session_service.create_session(
            app_name=runner_instance.app_name, user_id=USER_ID, session_id=session_name
        )
    except Exception:
        session = await runner_instance.session_service.get_session(
            app_name=runner_instance.app_name, user_id=USER_ID, session_id=session_name
        )

    if user_queries:
        if isinstance(user_queries, str): user_queries = [user_queries]

        for query_text in user_queries:
            print(f"\nUser > {query_text}")
            query_content = types.Content(role="user", parts=[types.Part(text=query_text)])

            # Retry Loop for Rate Limits
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    # Strict Keyword Arguments (Fix for your ADK version)
                    async for event in runner_instance.run_async(
                            new_message=query_content,
                            user_id=USER_ID,
                            session_id=session.id
                    ):
                        if event.content and event.content.parts:
                            part_text = event.content.parts[0].text
                            if part_text and part_text != "None":
                                print(f"{MODEL_NAME} > ", part_text)
                    break  # Success
                except ClientError as e:
                    if e.code == 429:
                        wait_time = 65
                        print(f"\n⚠️ Rate Limit Hit. Waiting {wait_time}s...")
                        await asyncio.sleep(wait_time)
                    else:
                        raise e
    else:
        print("No queries!")


async def inspect_state(runner_instance: Runner, session_id: str):
    """Inspects the backend state of a specific session."""
    session = await runner_instance.session_service.get_session(
        app_name=runner_instance.app_name, user_id=USER_ID, session_id=session_id
    )
    if session:
        print(f"\n--- State Inspection ({session_id}) ---")
        print(session.state)


# --- Main Execution ---
async def main():
    # 1. Define Agent with Tools
    agent = LlmAgent(
        model=Gemini(model=MODEL_NAME, retry_options=retry_config),
        name="stateful_assistant",
        description="A helpful assistant with manual state tools.",
        tools=[save_userinfo, retrieve_userinfo]
    )

    # 2. Define Persistence (Section 3)
    db_url = f"sqlite:///{DB_PATH}"
    session_service = DatabaseSessionService(db_url=db_url)

    # 3. Define Compaction App (Section 4)
    app = App(
        name=APP_NAME,
        root_agent=agent,
        events_compaction_config=EventsCompactionConfig(
            compaction_interval=3, overlap_size=1
        )
    )

    # 4. Initialize Runner
    runner = Runner(app=app, session_service=session_service)
    print("✅ Agent Initialized (Persistence + Compaction + State Tools)")

    # 5. Run Demo
    await run_session(runner,
                      ["My name is Sam and I live in Poland.", "What is my name?"],
                      "final_demo_session"
                      )

    await inspect_state(runner, "final_demo_session")

    # Cleanup
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"\n✅ Cleanup: Removed {DB_PATH}")


if __name__ == "__main__":
    asyncio.run(main())