"""Template URL patterns for labtests."""
from django.urls import path
from . import views
urlpatterns = [
    path("tests/menus/", views.test_menu_view, name="test_menu"),
]
