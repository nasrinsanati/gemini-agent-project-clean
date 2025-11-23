import os
import asyncio
import time
from typing import List, Any, Dict

from dotenv import load_dotenv

# --- ADK Imports ---
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.adk.tools import load_memory, preload_memory
from google.genai import types
from google.genai.errors import ClientError

# --- 1.2: Configure Gemini API Key ---
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found. Please ensure your .env file is in the project root and contains the key.")

os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

# --- 1.5: Configure Retry Options ---
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],
)

# --- Configuration Constants ---
APP_NAME = "MemoryDemoApp"
USER_ID = "demo_user"
MODEL_NAME = "gemini-2.0-flash-lite-preview-02-05"

# --- 6.2: Callback Function for Auto-Saving ---
async def auto_save_to_memory(callback_context):
    """Automatically save session to memory after each agent turn."""
    # We access the memory service and session from the context to perform the save
    await callback_context._invocation_context.memory_service.add_session_to_memory(
        callback_context._invocation_context.session
    )
    print("  💾 [Callback] Auto-saved session to memory!")

# --- 1.4: Helper functions ---
async def run_session(
    runner_instance: Runner,
    user_queries: list[str] | str,
    session_id: str = "default"
):
    """Helper function to run queries in a session and display responses."""
    print(f"\n### Session: {session_id}")

    session_service = runner_instance.session_service
    app_name = runner_instance.app_name

    try:
        session = await session_service.create_session(
            app_name=app_name, user_id=USER_ID, session_id=session_id
        )
    except Exception:
        session = await session_service.get_session(
            app_name=app_name, user_id=USER_ID, session_id=session_id
        )

    if isinstance(user_queries, str):
        user_queries = [user_queries]

    for query in user_queries:
        print(f"\nUser > {query}")
        query_content = types.Content(role="user", parts=[types.Part(text=query)])

        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Explicitly use keyword args for the runner
                async for event in runner_instance.run_async(
                    user_id=USER_ID,
                    session_id=session.id,
                    new_message=query_content
                ):
                    if event.content and event.content.parts:
                        text = event.content.parts[0].text
                        if text and text != "None":
                            print(f"Model: > {text}")
                break
            except ClientError as e:
                if e.code == 429:
                    wait_time = 65
                    print(f"\n⚠️ Rate Limit Hit (Attempt {attempt + 1}). Waiting {wait_time}s...")
                    await asyncio.sleep(wait_time)
                else:
                    raise e

# --- Main Execution ---
async def main():
    print("--- Initializing Services ---")
    # 1. Initialize Services
    memory_service = InMemoryMemoryService()
    session_service = InMemorySessionService()
    print("✅ Services initialized")

    # --- 6.3: Create Agent with Automation ---
    # This agent uses 'preload_memory' to always know the past
    # And 'after_agent_callback' to always save the future
    auto_memory_agent = LlmAgent(
        model=Gemini(model=MODEL_NAME, retry_options=retry_config),
        name="AutoMemoryAgent",
        instruction="Answer user questions.",
        tools=[preload_memory],  # Auto-Retrieval
        after_agent_callback=auto_save_to_memory,  # Auto-Storage
    )
    print("✅ Agent created with automatic memory saving!")

    # --- 6.4: Create Runner ---
    auto_runner = Runner(
        agent=auto_memory_agent,
        app_name=APP_NAME,
        session_service=session_service,
        memory_service=memory_service,
    )
    print("✅ Runner created.")

    # --- Test 1: Auto-Save ---
    print("\n--- Test 1: Auto-Save (Session A) ---")
    # We tell the agent something. The callback should trigger automatically after the reply.
    await run_session(
        auto_runner,
        "I gifted a new toy to my nephew on his 1st birthday!",
        "auto-save-test"
    )

    # --- Test 2: Auto-Retrieve ---
    print("\n--- Test 2: Auto-Retrieve (Session B) ---")
    # We ask about it in a NEW session.
    # 'preload_memory' should find the fact saved by the callback in Test 1.
    await run_session(
        auto_runner,
        "What did I gift my nephew?",
        "auto-save-test-2"
    )

if __name__ == "__main__":
    asyncio.run(main())