# home_automation_tools.py
# DESCRIPTION: Mock tools for controlling smart home devices.
# Usage: Import 'set_device_status' and add it to your agent's tools list.

from typing import Dict, Any


def set_device_status(location: str, device_id: str, status: str) -> Dict[str, Any]:
    """
    Sets the status of a smart home device.

    Args:
        location: The room where the device is located (e.g., "living room").
        device_id: The unique identifier for the device (e.g., "floor lamp").
        status: The desired status, either 'ON' or 'OFF'.

    Returns:
        A dictionary confirming the action.
    """
    # In a real app, this would call an IoT API.
    # For evaluation, we just print and return success to verify the call.
    print(f"[Tool] Setting {device_id} in {location} to {status}")
    return {
        "success": True,
        "message": f"Successfully set the {device_id} in {location} to {status.lower()}."
    }