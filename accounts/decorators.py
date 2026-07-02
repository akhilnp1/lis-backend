"""
accounts/decorators.py
Provides role-based access control decorators for template views.
Each decorator restricts a view to only the allowed roles.
Unauthorised users are redirected to the dashboard with an error message.
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def get_user_role(user):
    """
    Return the LIS role string for a Django user.
    Superusers are treated as Admin.
    Returns None if the user has no UserMaster profile.
    """
    if user.is_superuser:
        return "Admin"
    try:
        return user.user_master.role
    except Exception:
        return None


def role_required(*allowed_roles):
    """
    Decorator that restricts a view to users with one of the allowed roles.
    Usage:
        @role_required("Admin", "Physician")
        def my_view(request): ...

    Redirects to dashboard with an error message if access is denied.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")
            role = get_user_role(request.user)
            if role not in allowed_roles:
                messages.error(
                    request,
                    f"Access denied. This page is not available for your role ({role})."
                )
                return redirect("dashboard")
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


# Convenience shorthand decorators for common role sets
def admin_only(view_func):
    """Restrict view to Admin role only."""
    return role_required("Admin")(view_func)


def clinical_staff(view_func):
    """Allow Admin, Physician, and Nurse."""
    return role_required("Admin", "Physician", "Nurse")(view_func)


def ordering_roles(view_func):
    """Allow roles that can place orders: Admin, Physician, Nurse."""
    return role_required("Admin", "Physician", "Nurse")(view_func)


def phlebotomist_access(view_func):
    """Allow Admin and Phlebotomist."""
    return role_required("Admin", "Phlebotomist")(view_func)


def technician_access(view_func):
    """Allow Admin and LabTechnician."""
    return role_required("Admin", "LabTechnician")(view_func)
