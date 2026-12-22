"""Root URL configuration for ytnp_proj."""

from django.conf import settings
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("channels_app.urls")),
]

if settings.DEBUG and not settings.IS_TEST_MODE:
    import debug_toolbar

    urlpatterns = [path("__debug__/", include(debug_toolbar.urls)), *urlpatterns]
