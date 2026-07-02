"""
labtests/serializers.py
DRF serializers for TestMenuMaster and AssayMaster.
Includes uniqueness validation for assay_code (requirement rule #5).
"""

from rest_framework import serializers
from .models import TestMenuMaster, AssayMaster


class TestMenuSerializer(serializers.ModelSerializer):
    """Serializes test menu groups with assay count annotation."""
    assay_count = serializers.SerializerMethodField()

    class Meta:
        model = TestMenuMaster
        fields = [
            "id", "menu_code", "menu_name", "department",
            "description", "status", "assay_count",
            "created_at", "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def get_assay_count(self, obj):
        """Return number of active assays in this menu."""
        return obj.assays.filter(status="Active").count()


class AssaySerializer(serializers.ModelSerializer):
    """Full serializer for individual assay (test) records."""
    menu_name = serializers.CharField(source="menu.menu_name", read_only=True)
    department = serializers.CharField(source="menu.department", read_only=True)

    class Meta:
        model = AssayMaster
        fields = [
            "id", "menu", "menu_name", "department",
            "assay_code", "assay_name", "sample_type",
            "tat_hours", "price", "normal_range", "unit",
            "status", "created_at", "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def validate_assay_code(self, value):
        """Assay code must be unique across the entire catalogue (rule #5)."""
        qs = AssayMaster.objects.filter(assay_code=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "Test Code already exists. Please enter a unique code."
            )
        return value.upper()  # Normalise to uppercase
