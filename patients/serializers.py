"""
patients/serializers.py
DRF serializer for PatientMaster with field-level validation
matching the requirements in section 9 (Validation Rules).
"""

from rest_framework import serializers
from .models import PatientMaster


class PatientSerializer(serializers.ModelSerializer):
    """
    Full CRUD serializer for PatientMaster.
    Enforces: MRN uniqueness, name required, age 0-150, gender choices.
    """

    class Meta:
        model = PatientMaster
        fields = [
            "id", "mrn", "patient_name", "age", "gender",
            "nationality", "dob", "phone", "email",
            "status", "created_at", "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def validate_mrn(self, value):
        """MRN must be unique across all patient records."""
        qs = PatientMaster.objects.filter(mrn=value)
        # On update, exclude the current instance
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "MRN already exists. Please enter a unique Medical Record Number."
            )
        return value

    def validate_patient_name(self, value):
        """Patient name cannot be blank or whitespace-only."""
        if not value or not value.strip():
            raise serializers.ValidationError("Patient Name is required.")
        return value.strip()

    def validate_age(self, value):
        """Age must be a whole number between 0 and 150."""
        if value is None or value < 0 or value > 150:
            raise serializers.ValidationError(
                "Age must be a whole number between 0 and 150."
            )
        return value

    def validate_gender(self, value):
        """Gender must be one of the accepted values."""
        valid = [choice[0] for choice in PatientMaster.GENDER_CHOICES]
        if value not in valid:
            raise serializers.ValidationError("Please select a Gender.")
        return value


class PatientListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list/search views (fewer fields)."""

    class Meta:
        model = PatientMaster
        fields = ["id", "mrn", "patient_name", "age", "gender", "nationality", "status"]
