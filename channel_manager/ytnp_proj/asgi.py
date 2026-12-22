"""ASGI config for ytnp_proj."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ytnp_proj.settings")
application = get_asgi_application()
