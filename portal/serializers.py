"""
portal/serializers.py
Patient-safe views of orders/results. Deliberately narrower than the staff
serializers -- no internal user ids, no notes, no fields patients shouldn't see.
"""

from rest_framework import serializers
from orders.models import OrderTransaction
from results.models import Result


class ReportListSerializer(serializers.ModelSerializer):
    """One row per completed order, for the 'My Reports' list screen."""

    status_label = serializers.CharField(source="get_status_label", read_only=True)
    test_count = serializers.SerializerMethodField()

    class Meta:
        model = OrderTransaction
        fields = ["id", "order_no", "ordered_at", "status_label", "test_count"]

    def get_test_count(self, obj):
        return obj.lines.count()


class ReportResultSerializer(serializers.ModelSerializer):
    assay_name = serializers.CharField(source="assay.assay_name", read_only=True)
    assay_code = serializers.CharField(source="assay.assay_code", read_only=True)

    class Meta:
        model = Result
        fields = [
            "assay_code", "assay_name", "result_value", "unit",
            "normal_range", "flag", "remarks",
        ]


class ReportDetailSerializer(serializers.ModelSerializer):
    """Full printable report for one order, scoped to results only."""

    status_label = serializers.CharField(source="get_status_label", read_only=True)
    patient_name = serializers.CharField(source="patient.patient_name", read_only=True)
    mrn = serializers.CharField(source="patient.mrn", read_only=True)
    results = ReportResultSerializer(many=True, read_only=True)

    class Meta:
        model = OrderTransaction
        fields = [
            "id", "order_no", "ordered_at", "status_label",
            "patient_name", "mrn", "results",
        ]
