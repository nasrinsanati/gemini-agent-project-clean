# debug_import.py
import traceback
try:
    print("Attempting to import vertexai...")
    import vertexai
    print("✅ Success! vertexai found at:", vertexai.__file__)
except ImportError:
    print("❌ Import failed!")
    traceback.print_exc()
except Exception as e:
    print(f"❌ Other error during import: {e}")
    traceback.print_exc()