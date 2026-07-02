"""
patients/models.py
PatientMaster stores minimum demographic information for every patient
registered in the LIS. MRN is the primary business identifier.
"""

from django.db import models
import datetime


def generate_mrn():
    """
    Auto-generate a Medical Record Number in the format PAT-XXXXXX.
    Uses the current timestamp microseconds for uniqueness during initial insert;
    the unique constraint on the column prevents collisions.
    """
    ts = datetime.datetime.now().strftime("%Y%m%d%H%M%S%f")[-8:]
    return f"PAT-{ts}"


class PatientMaster(models.Model):
    """Stores every registered patient's demographic record."""

    GENDER_CHOICES = [
        ("Male", "Male"),
        ("Female", "Female"),
        ("Other", "Other"),
    ]

    STATUS_CHOICES = [
        ("Active", "Active"),
        ("Inactive", "Inactive"),
    ]

    # MRN: unique business key – can be auto-generated or manually entered
    mrn = models.CharField(max_length=20, unique=True, default=generate_mrn)
    patient_name = models.CharField(max_length=150)
    age = models.SmallIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    nationality = models.CharField(max_length=80)
    # dob is optional; if provided it can be used to auto-calculate age
    dob = models.DateField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(max_length=150, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="Active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "patient_master"
        ordering = ["-created_at"]
        verbose_name = "Patient"
        verbose_name_plural = "Patients"
        indexes = [
            # Index on mrn and patient_name for fast search queries
            models.Index(fields=["mrn"], name="idx_patient_mrn"),
            models.Index(fields=["patient_name"], name="idx_patient_name"),
        ]

    def __str__(self):
        return f"{self.mrn} – {self.patient_name}"

    def clean(self):
        """Server-side validation: age must be 0-150."""
        from django.core.exceptions import ValidationError
        if self.age is not None and (self.age < 0 or self.age > 150):
            raise ValidationError({"age": "Age must be a whole number between 0 and 150."})
