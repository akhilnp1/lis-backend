"""
labtests/views.py
REST API views for TestMenuMaster and AssayMaster.
Admin-only for write operations; all roles can read.
"""

from rest_framework import generics, filters, permissions, status
from rest_framework.response import Response
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from .models import TestMenuMaster, AssayMaster
from .serializers import TestMenuSerializer, AssaySerializer
from accounts.decorators import admin_only


# ---------------------------------------------------------------------------
# Template views
# ---------------------------------------------------------------------------

@admin_only
def test_menu_view(request):
    """Renders the test menu management admin screen. Admin only."""
    menus = TestMenuMaster.objects.prefetch_related("assays").all()
    return render(request, "test_menu.html", {"menus": menus})


# ---------------------------------------------------------------------------
# REST API views
# ---------------------------------------------------------------------------

class TestMenuListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/v1/tests/menus/ – List all test menus.
    POST /api/v1/tests/menus/ – Create a new test menu (Admin only).
    """
    queryset = TestMenuMaster.objects.all()
    serializer_class = TestMenuSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["menu_code", "menu_name", "department"]


class TestMenuDetailAPIView(generics.RetrieveUpdateAPIView):
    """GET / PUT /api/v1/tests/menus/{id}/"""
    queryset = TestMenuMaster.objects.all()
    serializer_class = TestMenuSerializer


class AssayListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/v1/tests/assays/ – List assays.
    POST /api/v1/tests/assays/ – Create assay (Admin only).
    Supports ?search=code|name and ?menu=id filters.
    ?active=true returns only Active assays (used by order entry).
    """
    serializer_class = AssaySerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["assay_code", "assay_name"]
    ordering_fields = ["assay_code", "assay_name"]

    def get_queryset(self):
        qs = AssayMaster.objects.select_related("menu").all()
        menu_id = self.request.query_params.get("menu")
        if menu_id:
            qs = qs.filter(menu_id=menu_id)
        # ?active=true OR ?status=Active both filter for order-entry dropdown (rule #6)
        if (self.request.query_params.get("active") == "true" or
                self.request.query_params.get("status") == "Active"):
            qs = qs.filter(status="Active")
        return qs


class AssayDetailAPIView(generics.RetrieveUpdateAPIView):
    """GET / PUT /api/v1/tests/assays/{id}/"""
    queryset = AssayMaster.objects.all()
    serializer_class = AssaySerializer
