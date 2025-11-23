import sys
import os

print("--- Python Executable Path ---")
print(sys.executable)

print("\n--- Installed Packages (google-cloud-aiplatform) ---")
try:
    import vertexai
    print("✅ Success! 'vertexai' is found.")
    print(f"Location: {vertexai.__file__}")
except ImportError:
    print("❌ FAILURE: 'vertexai' not found.")