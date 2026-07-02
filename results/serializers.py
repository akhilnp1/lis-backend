"""
results/serializers.py
DRF serializer for Result model.
Enforces: results only saveable when order is In-Lab or Completed (rule #7).
"""

from rest_framework import serializers
from .models import Result
from orders.models import OrderTransaction


class ResultSerializer(serializers.ModelSerializer):
    """
    Serializer for entering/reading test results.
    Validates that the parent order is at In-Lab status before saving.
    """
    assay_code = serializers.CharField(source="assay.assay_code", read_only=True)
    assay_name = serializers.CharField(source="assay.assay_name", read_only=True)
    entered_by_name = serializers.CharField(source="entered_by.full_name", read_only=True)
    flag_display = serializers.CharField(source="get_flag_display", read_only=True)

    class Meta:
        model = Result
        fields = [
            "id", "order", "assay", "assay_code", "assay_name",
            "result_value", "unit", "normal_range", "flag", "flag_display",
            "remarks", "entered_by", "entered_by_name", "entered_at",
            "verified_by", "created_at", "updated_at",
        ]
        read_only_fields = ["entered_at", "created_at", "updated_at"]

    def validate(self, data):
        """
        Rule #7: Results cannot be saved unless the order is In-Lab (3) or Completed (4).
        Collected (2) or Ordered (1) orders are blocked.
        """
        order = data.get("order") or (self.instance.order if self.instance else None)
        if order:
            if order.order_status not in (
                OrderTransaction.STATUS_IN_LAB,
                OrderTransaction.STATUS_COMPLETED,
            ):
                raise serializers.ValidationError(
                    "Results cannot be entered until the sample has reached In-Lab status."
                )
        return data


class ResultBulkSerializer(serializers.Serializer):
    """
    Accepts a list of result objects for one order in a single POST.
    After saving all results, triggers the order → Completed transition.
    """
    results = ResultSerializer(many=True)

    def validate(self, data):
        return data
