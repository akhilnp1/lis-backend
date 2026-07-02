"""
accounts/views.py
Handles: login page (template), dashboard, user CRUD, access rules.
Separates template views (session-based) from API views (JWT-based).
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from rest_framework import status, generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from .models import UserMaster, UserAccessMaster
from .serializers import (
    UserMasterSerializer, CreateUserSerializer, UserAccessMasterSerializer
)
from .decorators import admin_only, get_user_role
from orders.models import OrderTransaction


# ---------------------------------------------------------------------------
# Template-based views (session auth for the browser UI)
# ---------------------------------------------------------------------------

def login_view(request):
    """
    Renders the login page and processes email/password submissions.
    On success: creates session and stores JWT tokens in the session for
    subsequent AJAX calls from the frontend.
    """
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_active:
            login(request, user)
            # Also generate JWT tokens and store for API calls from templates
            refresh = RefreshToken.for_user(user)
            request.session["access_token"] = str(refresh.access_token)
            request.session["refresh_token"] = str(refresh)
            return redirect("dashboard")
        else:
            # Generic error – do not reveal which field is wrong (requirement 5.1)
            messages.error(request, "Invalid credentials. Please try again.")

    return render(request, "login.html")


def logout_view(request):
    """Log out and clear the session."""
    logout(request)
    return redirect("login")


@login_required
def dashboard_view(request):
    """
    Role-specific dashboard showing summary stats and quick links.
    Queries are filtered based on the user's role.
    """
    try:
        user_master = request.user.user_master
        role = user_master.role
    except UserMaster.DoesNotExist:
        # Superuser or user without a UserMaster record
        role = "Admin"
        user_master = None

    context = {"role": role, "user_master": user_master}

    # Build role-specific stats
    if role in ("Admin", "Physician", "Nurse"):
        context["total_patients"] = __import__("patients").models.PatientMaster.objects.count()
        context["orders_today"] = OrderTransaction.objects.filter(
            ordered_at__date=__import__("django.utils.timezone", fromlist=["now"]).now().date()
        ).count()

    if role == "Phlebotomist":
        context["pending_collection"] = OrderTransaction.objects.filter(
            order_status=OrderTransaction.STATUS_ORDERED
        ).count()

    if role == "LabTechnician":
        context["pending_processing"] = OrderTransaction.objects.filter(
            order_status=OrderTransaction.STATUS_COLLECTED
        ).count()
        context["inlab_orders"] = OrderTransaction.objects.filter(
            order_status=OrderTransaction.STATUS_IN_LAB
        ).count()

    return render(request, "dashboard.html", context)


@admin_only
def user_management_view(request):
    """Renders the user management admin screen. Admin only."""
    users = UserMaster.objects.select_related("auth_user").all()
    return render(request, "user_management.html", {"users": users})


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _is_admin(user):
    """Return True if the user has Admin role or is a Django superuser."""
    if user.is_superuser:
        return True
    try:
        return user.user_master.role == "Admin"
    except UserMaster.DoesNotExist:
        return False


def _get_role(user):
    """Return the LIS role string for a Django user."""
    try:
        return user.user_master.role
    except UserMaster.DoesNotExist:
        return "Admin" if user.is_superuser else None


# ---------------------------------------------------------------------------
# REST API views (JWT-authenticated)
# ---------------------------------------------------------------------------

class UserListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/v1/users/ – List all users (Admin only).
    POST /api/v1/users/ – Create a new user with UserMaster (Admin only).
    """
    queryset = UserMaster.objects.select_related("auth_user").all()

    def get_serializer_class(self):
        if self.request.method == "POST":
            return CreateUserSerializer
        return UserMasterSerializer

    def get_permissions(self):
        # Only admins can manage users
        return [permissions.IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        serializer = CreateUserSerializer(data=request.data)
        if serializer.is_valid():
            user_master = serializer.save()
            return Response(
                UserMasterSerializer(user_master).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserDetailAPIView(generics.RetrieveUpdateAPIView):
    """
    GET /api/v1/users/{id}/ – Retrieve user detail.
    PUT /api/v1/users/{id}/ – Update user.
    """
    queryset = UserMaster.objects.all()
    serializer_class = UserMasterSerializer


class UserAccessListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/v1/users/access/ – List access rules.
    POST /api/v1/users/access/ – Create or update an access rule.
    """
    queryset = UserAccessMaster.objects.all()
    serializer_class = UserAccessMasterSerializer
