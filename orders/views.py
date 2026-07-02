"""
orders/views.py
Handles lab order creation, status transitions, and worklist screens.
Status flow: Ordered(1) → Collected(2) → In-Lab(3) → Completed(4).
Only forward transitions are permitted; no rollback in v1.
"""

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from rest_framework import generics, filters, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import OrderTransaction, OrderLine
from .serializers import (
    OrderCreateSerializer, OrderDetailSerializer, OrderListSerializer
)
from accounts.models import UserMaster
from accounts.decorators import ordering_roles, phlebotomist_access, technician_access


# ---------------------------------------------------------------------------
# Template views
# ---------------------------------------------------------------------------

@ordering_roles
def order_entry_view(request):
    """Renders the lab order entry screen. Admin, Physician, and Nurse only."""
    return render(request, "order_entry.html")


@phlebotomist_access
def phlebotomist_worklist_view(request):
    """Renders the phlebotomist worklist. Admin and Phlebotomist only."""
    return render(request, "phlebotomist_worklist.html")


@technician_access
def technician_worklist_view(request):
    """Renders the lab technician worklist. Admin and LabTechnician only."""
    return render(request, "technician_worklist.html")


# ---------------------------------------------------------------------------
# REST API views
# ---------------------------------------------------------------------------

class OrderListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/v1/orders/ – List orders with optional filters.
    POST /api/v1/orders/ – Create a new order (Physician / Nurse / Admin).
    Filters: ?status=, ?patient=, ?date= (YYYY-MM-DD)
    """
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ["ordered_at", "order_status"]
    ordering = ["-ordered_at"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return OrderCreateSerializer
        return OrderListSerializer

    def get_queryset(self):
        """Apply optional filters from query parameters."""
        qs = OrderTransaction.objects.select_related(
            "patient", "ordered_by"
        ).prefetch_related("lines__assay")  # prefetch assay details for each line

        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(order_status=status_filter)

        patient_id = self.request.query_params.get("patient")
        if patient_id:
            qs = qs.filter(patient_id=patient_id)

        date_filter = self.request.query_params.get("date")
        if date_filter:
            qs = qs.filter(ordered_at__date=date_filter)

        mrn_filter = self.request.query_params.get("mrn")
        if mrn_filter:
            # Search both MRN and patient name so worklist live-search covers either input
            from django.db.models import Q
            qs = qs.filter(
                Q(patient__mrn__icontains=mrn_filter) |
                Q(patient__patient_name__icontains=mrn_filter)
            )

        return qs

    def perform_create(self, serializer):
        """Inject the current user as ordered_by before saving."""
        try:
            user_master = self.request.user.user_master
        except UserMaster.DoesNotExist:
            # Fallback for superuser without UserMaster – should not happen in prod
            raise Exception("User profile not found. Please contact admin.")
        serializer.save(ordered_by=user_master)


class OrderDetailAPIView(generics.RetrieveAPIView):
    """GET /api/v1/orders/{id}/ – Retrieve order with all lines and results."""
    queryset = OrderTransaction.objects.prefetch_related(
        "lines__assay", "results__assay"
    ).select_related("patient", "ordered_by")
    serializer_class = OrderDetailSerializer


class OrderCollectAPIView(APIView):
    """
    PATCH /api/v1/orders/{id}/collect/
    Phlebotomist action: advance order from Ordered(1) → Collected(2).
    Records collected_by and collected_at timestamp.
    """
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        order = get_object_or_404(OrderTransaction, pk=pk)

        # Only advance from Ordered status
        if order.order_status != OrderTransaction.STATUS_ORDERED:
            return Response(
                {"detail": "Only orders in 'Ordered' status can be collected."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user_master = request.user.user_master
        except UserMaster.DoesNotExist:
            return Response({"detail": "User profile not found."}, status=status.HTTP_403_FORBIDDEN)

        order.order_status = OrderTransaction.STATUS_COLLECTED
        order.collected_by = user_master
        order.collected_at = timezone.now()
        order.save(update_fields=["order_status", "collected_by", "collected_at", "updated_at"])

        return Response(
            {"detail": "Sample collected successfully.", "order_no": order.order_no},
            status=status.HTTP_200_OK
        )


class OrderReceiveAPIView(APIView):
    """
    PATCH /api/v1/orders/{id}/receive/
    Lab Technician action: advance from Collected(2) → In-Lab(3).
    Records received_by and received_at timestamp.
    """
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        order = get_object_or_404(OrderTransaction, pk=pk)

        if order.order_status != OrderTransaction.STATUS_COLLECTED:
            return Response(
                {"detail": "Only 'Collected' orders can be marked In-Lab."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user_master = request.user.user_master
        except UserMaster.DoesNotExist:
            return Response({"detail": "User profile not found."}, status=status.HTTP_403_FORBIDDEN)

        order.order_status = OrderTransaction.STATUS_IN_LAB
        order.received_by = user_master
        order.received_at = timezone.now()
        order.save(update_fields=["order_status", "received_by", "received_at", "updated_at"])

        return Response(
            {"detail": "Order marked as In-Lab.", "order_no": order.order_no},
            status=status.HTTP_200_OK
        )
