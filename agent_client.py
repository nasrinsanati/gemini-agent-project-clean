# agent_client.py
import os
import asyncio
import logging
import time
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.adk.tools.agent_tool import AgentTool
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.genai import types
from google.genai.errors import ClientError

# --- Setup ---
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")
logging.basicConfig(level=logging.INFO, format="%(message)s")

retry_config = types.HttpRetryOptions(
    attempts=5, exp_base=2, initial_delay=1, http_status_codes=[429, 500, 503]
)

# FIX: Use the model that connects successfully
MODEL_NAME = "gemini-2.0-flash-exp"

# --- Agents ---
product_catalog_client = RemoteA2aAgent(
    name="product_catalog_client",
    agent_card="http://localhost:8001/.well-known/agent-card.json",
    description="Remote product catalog agent."
)

customer_support_agent = LlmAgent(
    model=Gemini(model=MODEL_NAME, retry_options=retry_config),
    name="customer_support_agent",
    description="Customer support assistant.",
    instruction="""
    You are a customer support agent.
    Answer the user's product question by using the 'product_catalog_client' tool.
    Summarize the info you get back nicely.
    """,
    tools=[AgentTool(agent=product_catalog_client)],
)


# --- Main ---
async def main():
    print(f"✅ Client initialized with model: {MODEL_NAME}")

    APP_NAME = "customer_support_app"
    runner = InMemoryRunner(agent=customer_support_agent, app_name=APP_NAME)

    # Create Session
    await runner.session_service.create_session(
        app_name=APP_NAME, user_id="client", session_id="session_01"
    )

    query = "Do you have the Sony WH-1000XM5 headphones in stock? How much are they?"
    print(f"\nUser > {query}")

    user_content = types.Content(role="user", parts=[types.Part(text=query)])

    # --- ROBUST RETRY LOOP ---
    # This handles the 429 error by waiting and retrying automatically
    max_attempts = 5
    for attempt in range(max_attempts):
        try:
            # Run with strict keyword arguments
            async for event in runner.run_async(
                    new_message=user_content, user_id="client", session_id="session_01"
            ):
                if event.content and event.content.parts:
                    text = event.content.parts[0].text
                    if text and text != "None":
                        print(f"Support Agent > {text}")

            # If we get here, it worked!
            break

        except ClientError as e:
            if e.code == 429:
                wait_time = 70  # Wait 70s to clear the minute quota
                print(f"\n⚠️ Rate Limit Hit (Attempt {attempt + 1}/{max_attempts}). Waiting {wait_time}s...")
                await asyncio.sleep(wait_time)
            else:
                # Actual error (like 404 or 500), crash so we can see it
                print(f"❌ Error: {e}")
                break


if __name__ == "__main__":
    asyncio.run(main())