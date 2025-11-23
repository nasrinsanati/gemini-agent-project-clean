import os
import asyncio
import logging
import time
from dotenv import load_dotenv
from typing import Literal, Dict

# --- Imports ---
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
# Use Local Code Executor to avoid model-side restrictions
from google.adk.code_executors import UnsafeLocalCodeExecutor
from google.adk.events import Event
from google.genai import types
from google.genai.errors import ClientError

# --- Setup ---
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

logging.basicConfig(level=logging.INFO, format="%(message)s")

# --- Constants ---
APP_NAME = "financial_app"
USER_ID = "test-user-001"
SESSION_ID = "test-session-001"

# FIX: Use the specific stable version "002" to avoid 404 errors
MODEL_NAME = "gemini-1.5-flash-002"


# --- Tools ---
def get_fee_for_payment_method(payment_method: Literal["credit_card", "debit_card", "bank_transfer"]) -> dict:
    return {"status": "success", "fee_percent": 0.015}


def get_exchange_rate(source_currency: str, target_currency: str) -> dict:
    return {"status": "success", "rate": 0.93}


# --- Main Execution ---
async def main():
    print("--- 1. Initializing Components ---")

    # 1. Create the Agent
    agent = Agent(
        model=Gemini(model=MODEL_NAME),
        name="FinancialAgent",
        tools=[get_fee_for_payment_method, get_exchange_rate],
        instruction="You are a financial agent.",
        # Use Local Execution so the model just writes code, and your Mac runs it
        code_executor=UnsafeLocalCodeExecutor()
    )

    # 2. Create Session Service EXPLICITLY
    session_service = InMemorySessionService()

    # 3. Create Runner
    runner = Runner(
        agent=agent,
        app_name=APP_NAME,
        session_service=session_service
    )
    print(f"✅ Runner initialized with model: {MODEL_NAME}")

    # --- 2. Creating Session ---
    print(f"\n--- 2. Creating Session '{SESSION_ID}' ---")
    # Use keyword arguments for compatibility
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID
    )

    check_session = await session_service.get_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID
    )

    if check_session:
        print(f"✅ VERIFIED: Session '{SESSION_ID}' exists in memory!")
    else:
        print(f"❌ CRITICAL: Session creation failed.")
        return

    # --- 3. Running Agent ---
    print(f"\n--- 3. Running Agent ---")
    user_prompt = "I need to send 500 USD using a debit_card. What is the final amount in EUR?"
    print(f"User > {user_prompt}")

    user_content = types.Content(
        role="user",
        parts=[types.Part(text=user_prompt)]
    )

    # Retry Loop for Rate Limits
    max_retries = 5
    for attempt in range(max_retries):
        try:
            # Use Keyword Arguments for run_async
            async for event in runner.run_async(
                    new_message=user_content,
                    user_id=USER_ID,
                    session_id=SESSION_ID
            ):
                if event.content and event.content.parts:
                    text = event.content.parts[0].text
                    if text and text != "None":
                        print(f"Agent > {text}")
            break  # Success!

        except ClientError as e:
            if e.code == 429:
                wait_time = 60
                print(f"\n⚠️ Rate Limit Hit (Attempt {attempt + 1}). Waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"❌ API Error: {e}")
                break
        except Exception as e:
            print(f"\n❌ Execution Error: {e}")
            # Print full traceback to debug
            import traceback
            traceback.print_exc()
            break


if __name__ == "__main__":
    asyncio.run(main())