"""
urls.py for QualitySystem Django project.

This module defines the URL patterns for the project, including routes for accounts, shopfloor,
admin, and static/media files. It configures the main URL dispatcher for the Django application.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("accounts/", include("Accounts.urls")),
    path("", include("Shopfloor.urls")),
    # path("ai/", include("AI.urls")),
    # path("api/", include("API.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


urlpatterns.append(
    path("admin/", admin.site.urls),
)

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
