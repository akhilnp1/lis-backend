"""
portal/models.py
Backs the patient-facing mobile app login: a patient enters their MRN,
receives a one-time-passcode (OTP) on their registered phone/email, and
exchanges it for a short-lived portal access token.
"""

import random
from django.db import models
from django.utils import timezone
from patients.models import PatientMaster


def generate_otp():
    """6-digit numeric OTP, zero-padded."""
    return f"{random.randint(0, 999999):06d}"


class PatientOTP(models.Model):
    """One row per OTP issued. Old/expired rows can be purged periodically."""

    CHANNEL_CHOICES = [("email", "Email"), ("sms", "SMS")]

    patient = models.ForeignKey(PatientMaster, on_delete=models.CASCADE, related_name="otps")
    otp_code = models.CharField(max_length=6, default=generate_otp)
    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES, default="email")
    is_used = models.BooleanField(default=False)
    attempts = models.SmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        db_table = "patient_otp"
        ordering = ["-created_at"]
        verbose_name = "Patient OTP"
        verbose_name_plural = "Patient OTPs"

    def __str__(self):
        return f"OTP for {self.patient.mrn} ({'used' if self.is_used else 'active'})"

    def is_valid(self):
        """Valid if unused, not expired, and under the attempt limit."""
        return (not self.is_used) and self.expires_at > timezone.now() and self.attempts < 5
