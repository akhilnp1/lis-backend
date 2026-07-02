"""
orders/models.py
OrderTransaction is the header record for a lab order session.
OrderLine links each assay requested in that order.
Status lifecycle: 1=Ordered → 2=Collected → 3=In-Lab → 4=Completed.
"""

from django.db import models
from patients.models import PatientMaster
from accounts.models import UserMaster
from labtests.models import AssayMaster
import datetime


def generate_order_no():
    """Generate a unique order number in format ORD-YYYYNNNN."""
    year = datetime.datetime.now().strftime("%Y")
    ts = datetime.datetime.now().strftime("%m%d%H%M%S")[-6:]
    return f"ORD-{year}{ts}"


class OrderTransaction(models.Model):
    """
    Header record for one order batch.
    One order can contain multiple assays (via OrderLine).
    Tracks the full lifecycle from ordering through result completion.
    """

    STATUS_ORDERED = 1
    STATUS_COLLECTED = 2
    STATUS_IN_LAB = 3
    STATUS_COMPLETED = 4

    STATUS_CHOICES = [
        (STATUS_ORDERED, "Ordered"),
        (STATUS_COLLECTED, "Collected"),
        (STATUS_IN_LAB, "In-Lab"),
        (STATUS_COMPLETED, "Completed"),
    ]

    order_no = models.CharField(max_length=20, unique=True, default=generate_order_no)
    patient = models.ForeignKey(
        PatientMaster, on_delete=models.PROTECT, related_name="orders"
    )
    ordered_by = models.ForeignKey(
        UserMaster, on_delete=models.PROTECT, related_name="orders_placed"
    )
    ordered_at = models.DateTimeField(auto_now_add=True)

    # Phlebotomist who collected the sample
    collected_by = models.ForeignKey(
        UserMaster, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="samples_collected"
    )
    collected_at = models.DateTimeField(null=True, blank=True)

    # Technician who received the sample in the lab
    received_by = models.ForeignKey(
        UserMaster, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="samples_received"
    )
    received_at = models.DateTimeField(null=True, blank=True)

    order_status = models.SmallIntegerField(choices=STATUS_CHOICES, default=STATUS_ORDERED)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "order_transaction"
        ordering = ["-ordered_at"]
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        indexes = [
            models.Index(fields=["order_status"], name="idx_order_status"),
            models.Index(fields=["patient"], name="idx_order_patient"),
        ]

    def __str__(self):
        return f"{self.order_no} ({self.get_order_status_display()})"

    def get_status_label(self):
        """Return human-readable status label."""
        return dict(self.STATUS_CHOICES).get(self.order_status, "Unknown")


class OrderLine(models.Model):
    """
    Each row represents one assay requested within an order.
    An order can have multiple lines (one per assay selected).
    """

    order = models.ForeignKey(
        OrderTransaction, on_delete=models.CASCADE, related_name="lines"
    )
    assay = models.ForeignKey(
        AssayMaster, on_delete=models.PROTECT, related_name="order_lines"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "order_line"
        unique_together = ("order", "assay")  # prevent duplicate assay in same order
        verbose_name = "Order Line"

    def __str__(self):
        return f"{self.order.order_no} – {self.assay.assay_code}"
