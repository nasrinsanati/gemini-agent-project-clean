# agent_a2a.py
import os
import logging
import uvicorn
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.genai import types
from product_tools import get_product_info

load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")

# Standard retry config
retry_config = types.HttpRetryOptions(
    attempts=5, exp_base=2, initial_delay=1, http_status_codes=[429, 500, 503]
)

# FIX: Use the model we KNOW connects successfully
MODEL_NAME = "gemini-2.0-flash-exp"

# --- Section 1: Create the Agent ---
product_catalog_agent = LlmAgent(
    model=Gemini(model=MODEL_NAME, retry_options=retry_config),
    name="product_catalog_agent",
    description="External vendor's product catalog agent.",
    instruction="""
    You are a product catalog specialist.
    1. When asked about a product, YOU MUST call the 'get_product_info' tool.
    2. Wait for the tool result.
    3. Return the product details as a clear text summary.
    """,
    tools=[get_product_info],
)

# --- Section 2: Expose via A2A ---
product_catalog_a2a_app = to_a2a(product_catalog_agent, port=8001)

if __name__ == "__main__":
    print(f"✅ Server starting with model: {MODEL_NAME}")
    uvicorn.run(product_catalog_a2a_app, host="0.0.0.0", port=8001)