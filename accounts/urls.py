"""Template-based URL patterns for accounts."""
from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("users/", views.user_management_view, name="user_management"),
    path("", views.login_view),  # Root redirects to login
]
