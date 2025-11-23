# agent_observability.py
# DESCRIPTION: Day 4a - Demonstrates Observability with LoggingPlugin and structured logs.

import os
import asyncio
import logging
import time
from typing import List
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

# Setup
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

logging.basicConfig(
    filename="observability.log",
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    force=True
)

retry_config = types.HttpRetryOptions(
    attempts=5, exp_base=7, initial_delay=1, http_status_codes=[429, 500, 503]
)

MODEL_NAME = "gemini-2.0-flash-exp"

# Tools
def count_papers(papers: List[str]):
    return len(papers)

# Agents
google_search_agent = LlmAgent(
    name="google_search_agent",
    model=Gemini(model=MODEL_NAME, retry_options=retry_config),
    description="Searches for information using Google search",
    instruction="Use the google_search tool to find information.",
    tools=[google_search],
)

research_agent = LlmAgent(
    name="research_paper_finder",
    model=Gemini(model=MODEL_NAME, retry_options=retry_config),
    instruction="Find papers using search, count them using count_papers, and return the result.",
    tools=[AgentTool(agent=google_search_agent), count_papers],
)

# Execution
async def main():
    runner = InMemoryRunner(
        agent=research_agent,
        plugins=[LoggingPlugin()]
    )
    print("✅ Runner initialized with LoggingPlugin")
    await runner.run_debug("Find recent papers on quantum computing")

if __name__ == "__main__":
    # Simple retry wrapper
    try:
        asyncio.run(main())
    except ClientError as e:
        if e.code == 429:
            print("Rate limit hit.")