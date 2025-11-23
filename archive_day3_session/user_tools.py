# user_tools.py
# DESCRIPTION: Standard tools for saving and retrieving basic user context
# (Name, Country) using ADK Session State.

from typing import Dict, Any
from google.adk.tools.tool_context import ToolContext

def save_userinfo(
    tool_context: ToolContext, user_name: str, country: str
) -> Dict[str, Any]:
    """
    Records user name and country in session state.
    """
    # The 'user:' prefix is a convention for user-scoped state
    tool_context.state["user:name"] = user_name
    tool_context.state["user:country"] = country
    return {"status": "success", "message": f"Saved: {user_name} from {country}"}

def retrieve_userinfo(tool_context: ToolContext) -> Dict[str, Any]:
    """
    Retrieves user name and country from session state.
    """
    user_name = tool_context.state.get("user:name", "Unknown")
    country = tool_context.state.get("user:country", "Unknown")
    return {"status": "success", "user_name": user_name, "country": country}