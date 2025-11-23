import os
import google.auth
from google.auth.transport.requests import Request
import requests
import json

# --- Configuration ---
# ✅ UPDATED: Your new Agent Resource ID
AGENT_RESOURCE_ID = "projects/60567377031/locations/us-central1/reasoningEngines/3220438771430326272"
REGION = "us-central1"


def get_access_token():
    """Retrieves the current Google Cloud auth token."""
    credentials, project = google.auth.default()
    credentials.refresh(Request())
    return credentials.token


def main():
    print(f"--- Testing Agent via REST API ---")
    print(f"Target: {AGENT_RESOURCE_ID}")

    # 1. Construct the API URL
    url = f"https://{REGION}-aiplatform.googleapis.com/v1beta1/{AGENT_RESOURCE_ID}:query"

    # 2. Get Authentication
    try:
        token = get_access_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    except Exception as e:
        print(f"❌ Auth Error: {e}")
        print("Tip: Run 'gcloud auth application-default login' in your terminal.")
        return

    # 3. Prepare the Payload
    # The REST API expects 'input' as the top-level key.
    # Inside 'input', we provide the arguments for your Python query() function.
    # Your deployed function is: def query(self, user_query: str)
    # So we pass: {"user_query": "..."}
    payload = {
        "input": {
            "user_query": "What is the weather in Tokyo?"
        }
    }

    # 4. Send Request
    print(f"\nSending POST request to: {url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")

    try:
        response = requests.post(url, headers=headers, json=payload)

        if response.status_code == 200:
            result = response.json()
            print("\n✅ Success! Agent Response:")
            # The agent returns a dictionary {"output": "text response"}
            print(json.dumps(result, indent=2))
        else:
            print(f"\n❌ Request Failed (Status {response.status_code}):")
            print(response.text)

    except Exception as e:
        print(f"\n❌ Connection Error: {e}")


if __name__ == "__main__":
    main()