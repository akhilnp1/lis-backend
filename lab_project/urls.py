"""
Root URL configuration for the Laboratory Information System.
- /api/v1/  → REST API endpoints (JWT-authenticated)
- /         → Template-based frontend views
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Django admin (useful for superuser data management)
    path("admin/", admin.site.urls),

    # REST API namespace – all API routes live under /api/v1/
    path("api/v1/auth/", include("accounts.api_urls")),
    path("api/v1/patients/", include("patients.api_urls")),
    path("api/v1/tests/", include("labtests.api_urls")),
    path("api/v1/orders/", include("orders.api_urls")),
    path("api/v1/users/", include("accounts.user_api_urls")),
    path("api/v1/portal/", include("portal.api_urls")),  # patient-facing mobile app

    # Template-based frontend routes
    path("", include("accounts.urls")),
    path("", include("patients.urls")),
    path("", include("orders.urls")),
    path("", include("results.urls")),
    path("", include("labtests.urls")),  # Test catalogue page
]
