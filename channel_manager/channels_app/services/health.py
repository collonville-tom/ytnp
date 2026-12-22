"""Health check domain service for channel_manager."""


def get_health_status() -> dict[str, str]:
    """Return the current operational status payload of the service."""
    return {"status": "ok"}
