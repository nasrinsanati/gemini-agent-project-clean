import os
import vertexai
from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.adk.events import Event
from google.genai import types
import asyncio

# Initialize Vertex AI
vertexai.init(
    project=os.environ.get("GOOGLE_CLOUD_PROJECT"),
    location=os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1"),
)


def get_weather(city: str) -> dict:
    """Returns weather information for a given city."""
    weather_data = {
        "san francisco": {"status": "success",
                          "report": "The weather in San Francisco is sunny with a temperature of 72°F (22°C)."},
        "new york": {"status": "success",
                     "report": "The weather in New York is cloudy with a temperature of 65°F (18°C)."},
        "london": {"status": "success", "report": "The weather in London is rainy with a temperature of 58°F (14°C)."},
        "tokyo": {"status": "success", "report": "The weather in Tokyo is clear with a temperature of 70°F (21°C)."},
        "paris": {"status": "success",
                  "report": "The weather in Paris is partly cloudy with a temperature of 68°F (20°C)."}
    }
    city_lower = city.lower().strip()
    if city_lower in weather_data:
        return weather_data[city_lower]
    return {
        "status": "error",
        "error_message": f"Weather information for '{city}' is not available."
    }


# Define the Agent
root_agent = Agent(
    name="weather_assistant",
    model="gemini-1.5-flash",
    description="A helpful weather assistant.",
    instruction="You are a friendly weather assistant. Use get_weather to find info.",
    tools=[get_weather]
)


# --- NEW: Explicit Entry Point for Agent Engine ---
# This function is what the remote client will actually call.
def query(input: str) -> dict:
    """
    Entry point for the deployed Agent Engine.
    Takes a user string and returns the agent's response.
    """

    async def run_async_query():
        # We use a fresh runner for each request to keep it stateless/simple for this demo
        runner = InMemoryRunner(agent=root_agent)

        # Create a temporary session
        await runner.session_service.create_session(
            app_name="weather_app", user_id="cloud_user", session_id="cloud_session"
        )

        user_content = types.Content(role="user", parts=[types.Part(text=input)])

        response_text = ""
        # Run the agent
        async for event in runner.run_async(
                new_message=user_content,
                user_id="cloud_user",
                session_id="cloud_session"
        ):
            if event.content and event.content.parts:
                text = event.content.parts[0].text
                if text and text != "None":
                    response_text += text
        return {"output": response_text}

    # Agent Engine expects a synchronous return, so we run the async function
    return asyncio.run(run_async_query())