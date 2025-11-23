# memory_inspector.py
# DESCRIPTION: A tool to manually search and display stored memories.
# Usage: Call 'inspect_memory' with your app config to see what the agent knows.

from google.adk.memory import BaseMemoryService


async def inspect_memory(
        memory_service: BaseMemoryService,
        app_name: str,
        user_id: str,
        query: str = "*"
):
    """
    Searches and prints memories stored for a specific user.

    Args:
        memory_service: The active memory service instance.
        app_name: The application namespace.
        user_id: The user ID to inspect.
        query: The search query (default "*" attempts to match broad context,
               though specific keywords work best with InMemoryService).
    """
    print(f"\n--- 🧠 Memory Inspection for User: {user_id} ---")
    print(f"Query: '{query}'")

    try:
        # Perform the search
        search_response = await memory_service.search_memory(
            app_name=app_name, user_id=user_id, query=query
        )

        if not search_response.memories:
            print("  (No memories found matching the query)")
            return

        print(f"  Found {len(search_response.memories)} relevant memories:")
        for i, memory in enumerate(search_response.memories, 1):
            # Extract text content safely
            content_text = "(empty)"
            if memory.content and memory.content.parts:
                content_text = memory.content.parts[0].text
                # Truncate for readability
                if len(content_text) > 100:
                    content_text = content_text[:97] + "..."

            print(f"  {i}. [{memory.author}]: {content_text}")

    except Exception as e:
        print(f"  ❌ Error inspecting memory: {e}")