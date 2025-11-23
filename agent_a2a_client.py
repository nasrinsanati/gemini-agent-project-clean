# agent_a2a_client.py
# DESCRIPTION: The "Client" agent. Connects to the remote Vendor Agent to answer user questions.
# USAGE: Run this file AFTER starting 'agent_a2a_server.py'.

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
MODEL_NAME = "gemini-2.0-flash-exp"

# --- Agent Definitions ---
product_catalog_client = RemoteA2aAgent(
    name="product_catalog_client",
    agent_card="http://localhost:8001/.well-known/agent-card.json",
    description="A remote agent that has product information."
)

customer_support_agent = LlmAgent(
    model=Gemini(model=MODEL_NAME, retry_options=retry_config),
    name="customer_support_agent",
    description="A helpful customer support assistant.",
    instruction="""
    You are a customer support agent.
    Answer the user's product question by using the 'product_catalog_client' tool.
    Summarize the info you get back nicely.
    """,
    tools=[AgentTool(agent=product_catalog_client)],
)


# --- Main Execution ---
async def main():
    print(f"✅ Client initialized. Connecting to server...")

    APP_NAME = "customer_support_app"
    runner = InMemoryRunner(agent=customer_support_agent, app_name=APP_NAME)

    # Initialize Session
    await runner.session_service.create_session(
        app_name=APP_NAME, user_id="client", session_id="session_01"
    )

    query = "Do you have the Sony WH-1000XM5 headphones in stock? How much are they?"
    print(f"\nUser > {query}")

    user_content = types.Content(role="user", parts=[types.Part(text=query)])

    # Retry Loop for Rate Limits
    max_attempts = 5
    for attempt in range(max_attempts):
        try:
            async for event in runner.run_async(
                    new_message=user_content, user_id="client", session_id="session_01"
            ):
                if event.content and event.content.parts:
                    text = event.content.parts[0].text
                    if text and text != "None":
                        print(f"Support Agent > {text}")
            break
        except ClientError as e:
            if e.code == 429:
                wait_time = 70
                print(f"\n⚠️ Rate Limit Hit. Waiting {wait_time}s...")
                await asyncio.sleep(wait_time)
            else:
                print(f"❌ Error: {e}")
                break


if __name__ == "__main__":
    asyncio.run(main())