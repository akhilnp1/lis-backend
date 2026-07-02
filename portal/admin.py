from django.contrib import admin
from .models import PatientOTP


@admin.register(PatientOTP)
class PatientOTPAdmin(admin.ModelAdmin):
    list_display = ("patient", "channel", "is_used", "attempts", "created_at", "expires_at")
    list_filter = ("channel", "is_used")
    search_fields = ("patient__mrn", "patient__patient_name")
    readonly_fields = ("otp_code", "created_at")
