# memory_callbacks.py
# DESCRIPTION: Callback functions to automate memory storage in ADK agents.
# Usage: Pass 'auto_save_to_memory' to the 'after_agent_callback' parameter of your Agent.

import logging

async def auto_save_to_memory(callback_context):
    """
    Automatically saves the current session content to the memory service
    after each agent turn.
    """
    try:
        # Access the memory service and session from the context provided by the runner
        await callback_context._invocation_context.memory_service.add_session_to_memory(
            callback_context._invocation_context.session
        )
        # Using print for visibility in this demo, but logging is better for production
        print("  💾 [Callback] Auto-saved session to memory!")
    except Exception as e:
        # If the memory service fails (e.g., database error), the conversation continues
        print(f"  ⚠️ [Callback] Failed to auto-save memory: {e}")