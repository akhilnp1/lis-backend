"""Labtests API URL patterns – mounted at /api/v1/tests/."""
from django.urls import path
from .views import (
    TestMenuListCreateAPIView, TestMenuDetailAPIView,
    AssayListCreateAPIView, AssayDetailAPIView,
)

urlpatterns = [
    path("menus/", TestMenuListCreateAPIView.as_view(), name="api_menus"),
    path("menus/<int:pk>/", TestMenuDetailAPIView.as_view(), name="api_menu_detail"),
    path("assays/", AssayListCreateAPIView.as_view(), name="api_assays"),
    path("assays/<int:pk>/", AssayDetailAPIView.as_view(), name="api_assay_detail"),
]
