# observability_agent_final.py
# DESCRIPTION: Final reference implementation for Day 4a.
# Demonstrates: Logging configuration, Built-in Observability (LoggingPlugin),
# and robust error handling for production-style execution.

import os
import asyncio
import logging
import time
from dotenv import load_dotenv

# ADK Imports
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.google_search_tool import google_search
from google.adk.runners import InMemoryRunner
from google.adk.plugins.logging_plugin import LoggingPlugin
from google.genai import types
from google.genai.errors import ClientError

# Import our modular tools
from research_tools import count_papers

# --- Setup ---
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found in .env")
os.environ["GOOGLE_API_KEY"] = api_key

# 1. Configure Production Logging
# This writes structured logs to a file, essential for debugging later.
logging.basicConfig(
    filename="observability_demo.log", # Dedicated log file for this demo
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    force=True
)

# 2. Configure Retry Logic
retry_config = types.HttpRetryOptions(
    attempts=5, exp_base=7, initial_delay=1, http_status_codes=[429, 500, 503]
)

MODEL_NAME = "gemini-2.0-flash-exp"

# --- Agent Definitions ---
google_search_agent = LlmAgent(
    name="google_search_agent",
    model=Gemini(model=MODEL_NAME, retry_options=retry_config),
    description="Searches for information using Google search",
    instruction="Use the google_search tool to find information on the given topic.",
    tools=[google_search],
)

research_agent = LlmAgent(
    name="research_paper_finder",
    model=Gemini(model=MODEL_NAME, retry_options=retry_config),
    instruction="""Your task is to find research papers and count them.
    1) Find papers on the topic using 'google_search_agent'.
    2) Pass the found papers to 'count_papers' to count them.
    3) Return the list and the count.""",
    tools=[AgentTool(agent=google_search_agent), count_papers],
)

# --- Main Execution ---
async def main_logic():
    # Initialize Runner with Built-in Observability
    runner = InMemoryRunner(
        agent=research_agent,
        plugins=[LoggingPlugin()] # Automatically logs traces and metrics
    )
    print("✅ Runner initialized with LoggingPlugin")
    print("📊 Logs are being written to 'observability_demo.log'\n")

    # run_debug handles session creation and execution automatically
    await runner.run_debug("Find recent papers on quantum computing")

def main():
    max_retries = 3
    for attempt in range(max_retries):
        try:
            asyncio.run(main_logic())
            break
        except ClientError as e:
            if e.code == 429:
                print(f"\n⚠️ Rate Limit Hit. Waiting 60s...")
                time.sleep(60)
            else:
                raise e

if __name__ == "__main__":
    main()