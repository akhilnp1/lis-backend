"""
patients/views.py
Template views + REST API views for patient registration and search.
Roles with access: Admin, Physician, Nurse (read for all roles).
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from rest_framework import generics, filters, permissions, status
from rest_framework.response import Response

from .models import PatientMaster
from .serializers import PatientSerializer, PatientListSerializer
from accounts.decorators import role_required, clinical_staff


# ---------------------------------------------------------------------------
# Template views
# ---------------------------------------------------------------------------

@clinical_staff
def patient_register_view(request):
    """Renders the patient registration form. Admin, Physician, and Nurse only."""
    context = {}
    return render(request, "patient_register.html", context)


@login_required
def patient_list_view(request):
    """Renders the patient search and list screen. All roles can access."""
    return render(request, "patient_list.html")


@clinical_staff
def patient_detail_view(request, pk):
    """Renders a single patient's detail/edit form. Admin, Physician, and Nurse only."""
    patient = get_object_or_404(PatientMaster, pk=pk)
    return render(request, "patient_register.html", {"patient": patient})


# ---------------------------------------------------------------------------
# REST API views
# ---------------------------------------------------------------------------

class PatientListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/v1/patients/ – List all patients with optional search.
    POST /api/v1/patients/ – Register a new patient.
    Supports ?search=MRN_or_name query parameter.
    """
    queryset = PatientMaster.objects.all()
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["mrn", "patient_name", "phone"]
    ordering_fields = ["patient_name", "created_at"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        # Use lightweight serializer for list; full for create
        if self.request.method == "GET":
            return PatientListSerializer
        return PatientSerializer


class PatientDetailAPIView(generics.RetrieveUpdateAPIView):
    """
    GET   /api/v1/patients/{id}/ – Retrieve full patient record.
    PUT   /api/v1/patients/{id}/ – Full update.
    PATCH /api/v1/patients/{id}/ – Partial update (e.g. status change).
    """
    queryset = PatientMaster.objects.all()
    serializer_class = PatientSerializer
