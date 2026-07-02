"""
accounts/api_urls.py
JWT authentication endpoints: login, logout, token refresh.
Mounted at /api/v1/auth/ in the root URL config.
"""

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .api_views import LoginAPIView, LogoutAPIView

urlpatterns = [
    path("login/", LoginAPIView.as_view(), name="api_login"),
    path("logout/", LogoutAPIView.as_view(), name="api_logout"),
    path("token/refresh/", TokenRefreshView.as_view(), name="api_token_refresh"),
]
