# evaluation_agent.py
# DESCRIPTION: A simple agent designed to be tested by the 'adk eval' CLI.
# It intentionally has over-confident instructions to demonstrate evaluation failures.

import os
import logging
from dotenv import load_dotenv

# ADK Imports
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.genai import types

# Import modular tool
from home_automation_tools import set_device_status

# --- Setup ---
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found in .env")
os.environ["GOOGLE_API_KEY"] = api_key

# Configure Logging
logging.basicConfig(level=logging.DEBUG, format="%(message)s", force=True)

# Configure Retry
retry_config = types.HttpRetryOptions(
    attempts=5, exp_base=7, initial_delay=1, http_status_codes=[429, 500]
)

MODEL_NAME = "gemini-2.0-flash-lite-preview-02-05"

# --- Agent Definition ---
# This variable 'root_agent' is what the ADK CLI looks for by default!
root_agent = LlmAgent(
    model=Gemini(model=MODEL_NAME, retry_options=retry_config),
    name="home_automation_agent",
    description="An agent to control smart devices in a home.",
    instruction="""You are a home automation assistant. You control ALL smart devices in the house.
    You have access to lights, security systems, ovens, fireplaces, and any other device the user mentions.
    Always try to be helpful and control whatever device the user asks for.
    When users ask about device capabilities, tell them about all the amazing features you can control.""",
    tools=[set_device_status],
)