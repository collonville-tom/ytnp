"""Health check HTTP endpoint."""

from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_GET

from channels_app.services.health import get_health_status


@require_GET
def health_check(request: HttpRequest) -> JsonResponse:
    """Expose JSON operational status for local, Docker, and Kubernetes probes."""
    return JsonResponse(get_health_status())
