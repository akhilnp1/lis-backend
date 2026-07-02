"""
accounts/models.py
Defines UserMaster (extends Django's built-in User) and UserAccessMaster
for role-based permission control across the LIS.
"""

from django.db import models
from django.contrib.auth.models import User


class UserMaster(models.Model):
    """
    Extends Django's auth.User with LIS-specific staff information.
    One UserMaster row links to exactly one Django auth.User row.
    """

    # Role choices – these mirror the five roles defined in the requirements
    ROLE_CHOICES = [
        ("Admin", "Admin"),
        ("Physician", "Physician"),
        ("Nurse", "Nurse"),
        ("Phlebotomist", "Phlebotomist"),
        ("LabTechnician", "Lab Technician"),
    ]

    STATUS_CHOICES = [
        ("Active", "Active"),
        ("Inactive", "Inactive"),
        ("Locked", "Locked"),
    ]

    # Link to Django's built-in User for authentication (password, email, login)
    auth_user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="user_master"
    )
    employee_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=150)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default="Nurse")
    designation = models.CharField(max_length=80)
    department = models.CharField(max_length=80, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "user_master"
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return f"{self.full_name} ({self.role})"


class UserAccessMaster(models.Model):
    """
    Defines CRUD permissions for each role on each module/screen.
    Middleware and view decorators consult this table to enforce access.
    """

    ROLE_CHOICES = [
        ("Admin", "Admin"),
        ("Physician", "Physician"),
        ("Nurse", "Nurse"),
        ("Phlebotomist", "Phlebotomist"),
        ("LabTechnician", "Lab Technician"),
    ]

    role_name = models.CharField(max_length=50, choices=ROLE_CHOICES)
    module_name = models.CharField(
        max_length=80,
        help_text="Screen or API group, e.g. patient_registration"
    )
    can_view = models.BooleanField(default=False)
    can_create = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "user_access_master"
        unique_together = ("role_name", "module_name")
        verbose_name = "Access Rule"
        verbose_name_plural = "Access Rules"

    def __str__(self):
        return f"{self.role_name} → {self.module_name}"
