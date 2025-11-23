import asyncio
import os
from dotenv import load_dotenv

# --- 1. Standard ADK Imports (These were missing!) ---
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import preload_memory
from google.genai import types

# --- 2. Import Your Modular Custom Tools ---
# Ensure these files (memory_setup.py, etc.) exist in the same folder!
from archive_day3_session.memory_setup import create_memory_service
from archive_day3_session.memory_callbacks import auto_save_to_memory
from archive_day3_session.memory_inspector import inspect_memory

# --- Setup ---
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")


async def main():
    # 1. Setup Services using your modular factory
    memory_service = create_memory_service()
    session_service = InMemorySessionService()

    # 2. Create Agent with Automation
    # We use the "lite" model for speed/cost in this demo
    agent = LlmAgent(
        model=Gemini(model="gemini-2.0-flash-lite-preview-02-05"),
        name="MySmartBot",
        instruction="You are a helpful assistant that remembers user details.",
        tools=[preload_memory],  # Auto-Retrieval
        after_agent_callback=auto_save_to_memory  # Auto-Storage from your module
    )

    # 3. Create Runner
    runner = Runner(
        agent=agent,
        app_name="my_new_app",
        session_service=session_service,
        memory_service=memory_service
    )

    print("✅ Agent & Services Initialized")

    # 4. Run a quick test to prove it works
    # Note: We use the simple run_async loop here for brevity
    user_msg = "Hi, my name is Alice."
    print(f"\nUser > {user_msg}")

    async for event in runner.run_async(
            new_message=types.Content(role="user", parts=[types.Part(text=user_msg)]),
            user_id="default_user",
            session_id="session_01"
    ):
        if event.content and event.content.parts:
            print(f"Agent > {event.content.parts[0].text}")

    # 5. Debug Memory using your modular inspector
    await inspect_memory(memory_service, "my_new_app", "default_user", "What is my name?")


if __name__ == "__main__":
    asyncio.run(main())