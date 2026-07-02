"""
results/models.py
Results stores the numeric or text result for each assay within an order.
Results can only be entered when the order is In-Lab (status=3).
"""

from django.db import models
from orders.models import OrderTransaction
from labtests.models import AssayMaster
from accounts.models import UserMaster


class Result(models.Model):
    """
    One row per assay result within an order.
    flag field: H=High, L=Low, CR=Critical, N=Normal.
    """

    FLAG_CHOICES = [
        ("N", "Normal"),
        ("H", "High"),
        ("L", "Low"),
        ("CR", "Critical"),
    ]

    order = models.ForeignKey(
        OrderTransaction, on_delete=models.CASCADE, related_name="results"
    )
    assay = models.ForeignKey(
        AssayMaster, on_delete=models.PROTECT, related_name="results"
    )
    result_value = models.CharField(max_length=200)
    unit = models.CharField(max_length=40, blank=True, null=True)
    # Snapshot of normal range at time of entry (assay range may change later)
    normal_range = models.CharField(max_length=100, blank=True, null=True)
    flag = models.CharField(max_length=10, choices=FLAG_CHOICES, blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    entered_by = models.ForeignKey(
        UserMaster, on_delete=models.PROTECT, related_name="results_entered"
    )
    entered_at = models.DateTimeField(auto_now_add=True)
    # Optional senior verification step (v1: optional)
    verified_by = models.ForeignKey(
        UserMaster, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="results_verified"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "results"
        unique_together = ("order", "assay")  # one result per assay per order
        verbose_name = "Result"
        verbose_name_plural = "Results"

    def __str__(self):
        return f"{self.order.order_no} | {self.assay.assay_code} = {self.result_value}"
