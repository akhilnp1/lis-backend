"""User management API URLs – mounted at /api/v1/users/."""
from django.urls import path
from .views import UserListCreateAPIView, UserDetailAPIView, UserAccessListCreateAPIView

urlpatterns = [
    path("", UserListCreateAPIView.as_view(), name="api_users"),
    path("<int:pk>/", UserDetailAPIView.as_view(), name="api_user_detail"),
    path("access/", UserAccessListCreateAPIView.as_view(), name="api_access"),
]
