"""
labtests/models.py
TestMenuMaster groups tests by department (e.g. Haematology).
AssayMaster is the individual test catalogue linked to a menu.
"""

from django.db import models


class TestMenuMaster(models.Model):
    """
    A test menu represents a department panel, e.g. 'Serology Panel'.
    Each assay (individual test) belongs to one menu.
    """

    DEPARTMENT_CHOICES = [
        ("Serology", "Serology"),
        ("Haematology", "Haematology"),
        ("Biochemistry", "Biochemistry"),
        ("Microbiology", "Microbiology"),
        ("Immunology", "Immunology"),
        ("Other", "Other"),
    ]

    STATUS_CHOICES = [("Active", "Active"), ("Inactive", "Inactive")]

    menu_code = models.CharField(max_length=20, unique=True)
    menu_name = models.CharField(max_length=100)
    department = models.CharField(max_length=100, choices=DEPARTMENT_CHOICES)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "test_menu_master"
        verbose_name = "Test Menu"
        verbose_name_plural = "Test Menus"

    def __str__(self):
        return f"{self.menu_code} – {self.menu_name}"


class AssayMaster(models.Model):
    """
    Individual laboratory test (assay).
    Linked to a TestMenuMaster for grouping.
    Only Active assays can be added to new orders.
    """

    SAMPLE_TYPE_CHOICES = [
        ("Blood", "Blood"),
        ("Urine", "Urine"),
        ("Swab", "Swab"),
        ("Stool", "Stool"),
        ("CSF", "CSF"),
        ("Other", "Other"),
    ]

    STATUS_CHOICES = [("Active", "Active"), ("Inactive", "Inactive")]

    menu = models.ForeignKey(
        TestMenuMaster, on_delete=models.PROTECT, related_name="assays"
    )
    assay_code = models.CharField(max_length=20, unique=True)
    assay_name = models.CharField(max_length=150)
    sample_type = models.CharField(max_length=50, choices=SAMPLE_TYPE_CHOICES)
    tat_hours = models.SmallIntegerField(
        blank=True, null=True, help_text="Expected turnaround time in hours"
    )
    price = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )
    normal_range = models.CharField(
        max_length=100, blank=True, null=True,
        help_text="Reference range string, e.g. 4.5-11.0 x10³/µL"
    )
    unit = models.CharField(max_length=40, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "assay_master"
        verbose_name = "Assay"
        verbose_name_plural = "Assays"
        indexes = [
            models.Index(fields=["assay_code"], name="idx_assay_code"),
        ]

    def __str__(self):
        return f"{self.assay_code} – {self.assay_name}"
