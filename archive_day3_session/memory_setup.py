# memory_setup.py
# DESCRIPTION: Utilities for initializing ADK memory services.
# Usage: Import 'create_memory_service' to get a configured memory backend.

from google.adk.memory import InMemoryMemoryService


# In the future, you would import VertexAiMemoryBankService here for production

def create_memory_service(service_type="in_memory", **kwargs):
    """
    Factory function to create a Memory Service instance.

    Args:
        service_type: "in_memory" (default) or "vertex_ai" (future implementation).
        **kwargs: Additional configuration for the specific service.

    Returns:
        An instance of a BaseMemoryService implementation.
    """
    if service_type == "in_memory":
        # Ideal for local development and testing; resets on restart.
        return InMemoryMemoryService()

    # Placeholder for future production service
    # elif service_type == "vertex_ai":
    #     return VertexAiMemoryBankService(**kwargs)

    else:
        raise ValueError(f"Unknown memory service type: {service_type}")