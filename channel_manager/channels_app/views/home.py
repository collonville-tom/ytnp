"""Home page HTTP view."""

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET


@require_GET
def home(request: HttpRequest) -> HttpResponse:
    """Render the minimal landing page of the channel manager component."""
    return render(request, "channels_app/home.html")
