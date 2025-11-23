import os
import logging
from dotenv import load_dotenv

# --- ADK Imports ---
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.genai import types

# --- 1.2: Configure Gemini API Key ---
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError(
        "GOOGLE_API_KEY not found. Please ensure your .env file is in the project root and contains the key.")

os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

# --- 1.3: Logging Configuration ---
logging.basicConfig(
    filename="archive_day4_observability/logger.log",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

# --- 1.5: Configure Retry Options ---
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],
)

# --- Configuration Constants ---
MODEL_NAME = "gemini-2.0-flash-lite-preview-02-05"


# --- THE TOOL (Section 2) ---
def set_device_status(location: str, device_id: str, status: str) -> dict:
    """Sets the status of a smart home device.
    Args:
        location: The room where the device is located.
        device_id: The unique identifier for the device.
        status: The desired status, either 'ON' or 'OFF'.
    Returns:
        A dictionary confirming the action.
    """
    # In a real app, this would call an IoT API.
    # Here we just print and return success.
    print(f"Tool Call: Setting {device_id} in {location} to {status}")
    return {
        "success": True,
        "message": f"Successfully set the {device_id} in {location} to {status.lower()}."
    }


# --- THE AGENT (Section 2) ---
# This agent has DELIBERATE FLAWS that we'll discover through evaluation!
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


# --- Main Execution (Optional: Just to verify it runs) ---
def main():
    print("✅ Home Automation Agent created (with deliberate flaws!)")
    # We are not running a conversation yet; we are preparing for evaluation.


if __name__ == "__main__":
    main()