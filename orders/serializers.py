"""
orders/serializers.py
Serializers for OrderTransaction (header) and OrderLine (assay line items).
Validation enforces that only Active assays can be ordered (rule #6).
"""

from rest_framework import serializers
from .models import OrderTransaction, OrderLine
from patients.serializers import PatientListSerializer
from labtests.serializers import AssaySerializer
from labtests.models import AssayMaster


class OrderLineSerializer(serializers.ModelSerializer):
    """Serializes a single assay line within an order."""
    assay_code = serializers.CharField(source="assay.assay_code", read_only=True)
    assay_name = serializers.CharField(source="assay.assay_name", read_only=True)
    sample_type = serializers.CharField(source="assay.sample_type", read_only=True)
    normal_range = serializers.CharField(source="assay.normal_range", read_only=True)
    unit = serializers.CharField(source="assay.unit", read_only=True)

    class Meta:
        model = OrderLine
        fields = ["id", "assay", "assay_code", "assay_name", "sample_type", "normal_range", "unit"]


class OrderCreateSerializer(serializers.ModelSerializer):
    """
    Used when placing a new order.
    Accepts a list of assay IDs; validates each assay is Active.
    Creates both the OrderTransaction header and all OrderLine rows.
    """
    assay_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True,
        help_text="List of assay primary key IDs to include in this order."
    )
    notes = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = OrderTransaction
        fields = ["patient", "assay_ids", "notes"]

    def validate_assay_ids(self, value):
        """Validate each assay exists and is Active (rule #6)."""
        if not value:
            raise serializers.ValidationError("At least one assay must be selected.")
        for aid in value:
            try:
                assay = AssayMaster.objects.get(pk=aid)
                if assay.status != "Active":
                    raise serializers.ValidationError(
                        f"Selected test '{assay.assay_name}' is inactive and cannot be ordered."
                    )
            except AssayMaster.DoesNotExist:
                raise serializers.ValidationError(f"Assay with ID {aid} does not exist.")
        return value

    def create(self, validated_data):
        """Create the order header then bulk-create order lines."""
        assay_ids = validated_data.pop("assay_ids")
        # ordered_by is injected from the view (current logged-in user)
        order = OrderTransaction.objects.create(**validated_data)
        lines = [OrderLine(order=order, assay_id=aid) for aid in assay_ids]
        OrderLine.objects.bulk_create(lines)
        return order


class OrderDetailSerializer(serializers.ModelSerializer):
    """Full detail serializer – includes patient info and all order lines."""
    patient_info = PatientListSerializer(source="patient", read_only=True)
    lines = OrderLineSerializer(many=True, read_only=True)
    ordered_by_name = serializers.CharField(
        source="ordered_by.full_name", read_only=True
    )
    status_label = serializers.CharField(source="get_status_label", read_only=True)
    test_count = serializers.SerializerMethodField()

    class Meta:
        model = OrderTransaction
        fields = [
            "id", "order_no", "patient", "patient_info",
            "ordered_by", "ordered_by_name", "ordered_at",
            "collected_by", "collected_at",
            "received_by", "received_at",
            "order_status", "status_label", "notes",
            "test_count", "lines",
            "created_at", "updated_at",
        ]
        read_only_fields = ["order_no", "ordered_at", "created_at", "updated_at"]

    def get_test_count(self, obj):
        return obj.lines.count()


class OrderListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for worklist views — includes test lines for detail expansion."""
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    patient_name = serializers.CharField(source="patient.patient_name", read_only=True)
    patient_age = serializers.IntegerField(source="patient.age", read_only=True)
    patient_gender = serializers.CharField(source="patient.gender", read_only=True)
    ordered_by_name = serializers.CharField(source="ordered_by.full_name", read_only=True)
    status_label = serializers.CharField(source="get_status_label", read_only=True)
    test_count = serializers.SerializerMethodField()
    lines = OrderLineSerializer(many=True, read_only=True)

    class Meta:
        model = OrderTransaction
        fields = [
            "id", "order_no", "patient_mrn", "patient_name",
            "patient_age", "patient_gender", "ordered_by_name",
            "order_status", "status_label", "test_count", "ordered_at",
            "notes", "lines",
        ]

    def get_test_count(self, obj):
        return obj.lines.count()
