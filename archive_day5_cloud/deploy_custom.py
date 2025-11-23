import os
import asyncio
import vertexai
from vertexai.preview import reasoning_engines
from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types
from typing import Optional, Dict

# --- Configuration ---
PROJECT_ID = "gen-lang-client-0343673716"
REGION = "us-central1"
STAGING_BUCKET = "gs://gen-lang-client-0343673716-bucket"

# Initialize Local Vertex AI (for the deployment command itself)
vertexai.init(project=PROJECT_ID, location=REGION, staging_bucket=STAGING_BUCKET)


# --- Tools ---
def get_weather(city: str) -> Dict[str, str]:
    """Returns weather information for a given city."""
    weather_data = {
        "san francisco": {"status": "success", "report": "The weather in San Francisco is sunny with 72°F."},
        "new york": {"status": "success", "report": "The weather in New York is cloudy with 65°F."},
        "tokyo": {"status": "success", "report": "The weather in Tokyo is clear with 70°F."},
        "paris": {"status": "success", "report": "The weather in Paris is partly cloudy with 68°F."}
    }
    city_lower = city.lower().strip()
    # Use .get() to handle unknown cities gracefully
    result = weather_data.get(city_lower)
    if result:
        return result

    return {
        "status": "error",
        "error_message": f"Weather for '{city}' not found."
    }


# --- The Application Class ---
class WeatherAgentApp:
    def __init__(self):
        # Initialize configuration variables
        self.project_id = "gen-lang-client-0343673716"
        self.location = "us-central1"

        # Fix: Declare attributes in __init__ to satisfy linters
        self.agent: Optional[Agent] = None
        self.runner: Optional[InMemoryRunner] = None

    def set_up(self):
        """
        This method runs ONCE on the cloud server when it starts up.
        Initialize heavy objects here.
        """
        import vertexai  # Import inside function for cloud execution context

        # Initialize Vertex AI inside the container
        vertexai.init(project=self.project_id, location=self.location)

        self.agent = Agent(
            name="weather_assistant",
            model="gemini-1.5-flash",
            description="A helpful weather assistant.",
            instruction="You are a weather assistant. Use get_weather to answer questions.",
            tools=[get_weather]
        )
        self.runner = InMemoryRunner(agent=self.agent)

    # Fix: Renamed 'input' to 'user_query' to avoid shadowing Python's input()
    def query(self, user_query: str) -> str:
        """
        The entry point for the Agent Engine.
        """
        # Ensure set_up is called if it hasn't been (lazy init safety)
        if self.runner is None:
            self.set_up()

        async def run_async_query():
            # Safe access now that we checked self.runner
            assert self.runner is not None

            session_id = f"session-{os.urandom(4).hex()}"
            # Create session
            await self.runner.session_service.create_session(
                app_name="weather_app", user_id="cloud_user", session_id=session_id
            )

            # Create content object using the renamed argument
            user_msg = types.Content(role="user", parts=[types.Part(text=user_query)])

            response_text = ""
            # Run agent
            async for event in self.runner.run_async(
                    new_message=user_msg,
                    user_id="cloud_user",
                    session_id=session_id
            ):
                if event.content and event.content.parts:
                    text = event.content.parts[0].text
                    if text and text != "None":
                        response_text += text
            return response_text

        return asyncio.run(run_async_query())


print(f"🚀 Deploying WeatherAgentApp to {REGION}...")

try:
    # Deploy
    # Deploy
    # noinspection PyTypeHints
    # Inside deploy_custom.py
    # ...
    remote_agent = reasoning_engines.ReasoningEngine.create(
        WeatherAgentApp(),
        requirements=[
            "google-adk",
            "google-cloud-aiplatform",
            "opentelemetry-instrumentation-google-genai"
        ],
        display_name="weather-v6-final",  # <--- CHANGE THIS NAME (e.g. add v6)
    )
    # ...

    print("\n✅ Deployment Complete!")
    print(f"Resource ID: {remote_agent.resource_name}")

except Exception as e:
    print(f"\n❌ Deployment Failed: {e}")
