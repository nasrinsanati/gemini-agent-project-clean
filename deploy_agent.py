import os
import sys
import traceback

# --- Configuration ---
# ✅ I have filled this in for you based on your logs
PROJECT_ID = "gen-lang-client-0343673716"
REGION = "us-central1"

print(f"--- Deploying to Project: {PROJECT_ID} ---")

os.environ["GOOGLE_CLOUD_PROJECT"] = PROJECT_ID

# --- Imports & Initialization ---
print("1. Initializing Vertex AI SDK...")
try:
    import vertexai

    # Initialize Vertex AI with your project
    vertexai.init(project=PROJECT_ID, location=REGION)
    print("   ✅ Vertex AI Initialized successfully.")

    # Check for the Agent/Reasoning Engine module
    print("2. Checking for Agent Engine modules...")
    try:
        # Try the newest import path first
        from vertexai.preview import reasoning_engines

        print("   ✅ Success! Imported 'vertexai.preview.reasoning_engines'")
    except ImportError:
        try:
            # Fallback to the older path
            from vertexai.preview import agent_engines

            print("   ✅ Success! Imported 'vertexai.preview.agent_engines'")
        except ImportError:
            print("   ⚠️ Could not import Agent/Reasoning engines.")
            print("   (This might be okay if you are just setting up infrastructure)")

except ImportError:
    print("❌ Error: google-cloud-aiplatform not installed.")
    print("   Run: pip install google-cloud-aiplatform")
    sys.exit(1)
except Exception as e:
    print(f"❌ Setup Error: {e}")
    if "DefaultCredentialsError" in str(e):
        print("\n👉 Fix: You need to log in.")
        print("   Run this in your terminal: gcloud auth application-default login")
    sys.exit(1)

print("\n✅ Deployment Environment Ready.")