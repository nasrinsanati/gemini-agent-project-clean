# adk_utils.py
# DESCRIPTION: Reusable utilities for running and testing ADK agents.

import asyncio
import time
from google.adk.runners import Runner
from google.adk.events import Event
from google.genai import types
from google.genai.errors import ClientError


async def run_session(
        runner_instance: Runner,
        user_queries: list[str] | str,
        session_id: str = "default-session",
        user_id: str = "default-user",
        model_name: str = "Agent"
):
    """
    Reusable async function to run a conversation session with rate-limit handling.

    Args:
        runner_instance: The ADK Runner to execute.
        user_queries: A string or list of strings to send to the agent.
        session_id: Unique ID for the session (determines conversation history).
        user_id: Unique ID for the user.
        model_name: Name to display in the console output for the agent's replies.
    """
    print(f"\n--- Session: {session_id} ---")

    # Ensure session exists
    try:
        await runner_instance.session_service.create_session(
            app_name=runner_instance.app_name, user_id=user_id, session_id=session_id
        )
    except Exception:
        # If create fails, it likely exists; we just proceed.
        pass

    if isinstance(user_queries, str):
        user_queries = [user_queries]

    for query_text in user_queries:
        print(f"\nUser > {query_text}")
        query_content = types.Content(role="user", parts=[types.Part(text=query_text)])

        # Retry loop for Rate Limits (429)
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Execute the runner
                async for event in runner_instance.run_async(
                        new_message=query_content,
                        user_id=user_id,
                        session_id=session_id
                ):
                    if event.content and event.content.parts:
                        part_text = event.content.parts[0].text
                        if part_text and part_text != "None":
                            print(f"{model_name} > {part_text}")
                break  # Success
            except ClientError as e:
                if e.code == 429:
                    wait_time = 65
                    print(f"\n⚠️ Rate Limit Hit (Attempt {attempt + 1}). Waiting {wait_time}s...")
                    await asyncio.sleep(wait_time)
                else:
                    raise e