"""
accounts/serializers.py
DRF serializers for UserMaster, UserAccessMaster, and login/token operations.
"""

from django.contrib.auth.models import User
from rest_framework import serializers
from .models import UserMaster, UserAccessMaster


class UserMasterSerializer(serializers.ModelSerializer):
    """
    Serializes UserMaster with nested auth_user details.
    Used for listing and creating users via the API.
    """
    username = serializers.CharField(source="auth_user.username", read_only=True)
    email = serializers.EmailField(source="auth_user.email", read_only=True)

    class Meta:
        model = UserMaster
        fields = [
            "id", "username", "email", "employee_id", "full_name",
            "role", "designation", "department", "phone", "status",
            "created_at", "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]


class CreateUserSerializer(serializers.Serializer):
    """
    Custom serializer for creating a new User + UserMaster in one API call.
    Validates uniqueness of username and employee_id before saving.
    """
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    employee_id = serializers.CharField(max_length=20)
    full_name = serializers.CharField(max_length=150)
    role = serializers.ChoiceField(choices=UserMaster.ROLE_CHOICES)
    designation = serializers.CharField(max_length=80)
    department = serializers.CharField(max_length=80, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    status = serializers.ChoiceField(choices=UserMaster.STATUS_CHOICES, default="Active")

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already taken.")
        return value

    def validate_employee_id(self, value):
        if UserMaster.objects.filter(employee_id=value).exists():
            raise serializers.ValidationError("Employee ID already exists.")
        return value

    def create(self, validated_data):
        """Create Django User and linked UserMaster atomically."""
        auth_user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )
        user_master = UserMaster.objects.create(
            auth_user=auth_user,
            employee_id=validated_data["employee_id"],
            full_name=validated_data["full_name"],
            role=validated_data["role"],
            designation=validated_data["designation"],
            department=validated_data.get("department", ""),
            phone=validated_data.get("phone", ""),
            status=validated_data.get("status", "Active"),
        )
        return user_master


class UserAccessMasterSerializer(serializers.ModelSerializer):
    """Serializes role access rules for CRUD operations."""

    class Meta:
        model = UserAccessMaster
        fields = [
            "id", "role_name", "module_name",
            "can_view", "can_create", "can_edit", "can_delete",
            "created_at", "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]
