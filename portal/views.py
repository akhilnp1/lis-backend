"""
portal/views.py
Public-facing (no staff login required) endpoints that power the patient
mobile app:

    POST /api/v1/portal/request-otp/   {mrn}              -> sends OTP
    POST /api/v1/portal/verify-otp/    {mrn, otp}          -> returns token
    GET  /api/v1/portal/reports/                           -> list (auth'd)
    GET  /api/v1/portal/reports/<id>/                       -> detail (auth'd)
"""

from datetime import timedelta

from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from patients.models import PatientMaster
from orders.models import OrderTransaction
from .auth import PatientTokenAuthentication, IsPatientAuthenticated
from .models import PatientOTP
from .serializers import ReportListSerializer, ReportDetailSerializer
from .utils import send_otp, issue_patient_token

OTP_VALIDITY_MINUTES = 5
OTP_RESEND_COOLDOWN_SECONDS = 45

# Generic response used whenever an MRN doesn't match a record, so the API
# never confirms/denies whether a given MRN exists in the system.
GENERIC_OTP_SENT_MSG = "If the MRN is valid and has contact details on file, an access code has been sent."


class RequestOTPView(APIView):
    """Step 1 of patient login: MRN in, OTP sent to the patient's contact."""

    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        mrn = str(request.data.get("mrn", "")).strip()
        if not mrn:
            return Response({"detail": "MRN is required."}, status=status.HTTP_400_BAD_REQUEST)

        patient = PatientMaster.objects.filter(mrn__iexact=mrn, status="Active").first()
        if not patient:
            # Same response as success, on purpose -- don't leak MRN existence.
            return Response({"detail": GENERIC_OTP_SENT_MSG})

        cooldown_cutoff = timezone.now() - timedelta(seconds=OTP_RESEND_COOLDOWN_SECONDS)
        recent = PatientOTP.objects.filter(patient=patient, created_at__gte=cooldown_cutoff).exists()
        if recent:
            return Response(
                {"detail": "An access code was just sent. Please wait before requesting another."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        if not patient.email and not patient.phone:
            return Response({"detail": GENERIC_OTP_SENT_MSG})

        otp = PatientOTP.objects.create(
            patient=patient,
            expires_at=timezone.now() + timedelta(minutes=OTP_VALIDITY_MINUTES),
        )
        delivery = send_otp(patient, otp.otp_code)
        if delivery:
            otp.channel = delivery["channel"]
            otp.save(update_fields=["channel"])

        return Response({
            "detail": GENERIC_OTP_SENT_MSG,
            "sent_to": delivery["destination"] if delivery else None,
            "expires_in_minutes": OTP_VALIDITY_MINUTES,
        })


class VerifyOTPView(APIView):
    """Step 2 of patient login: MRN + OTP in, access token out."""

    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        mrn = str(request.data.get("mrn", "")).strip()
        otp_code = str(request.data.get("otp", "")).strip()
        if not mrn or not otp_code:
            return Response({"detail": "MRN and OTP are required."}, status=status.HTTP_400_BAD_REQUEST)

        patient = PatientMaster.objects.filter(mrn__iexact=mrn, status="Active").first()
        if not patient:
            return Response({"detail": "Invalid MRN or access code."}, status=status.HTTP_400_BAD_REQUEST)

        otp = PatientOTP.objects.filter(patient=patient, is_used=False).order_by("-created_at").first()
        if not otp or not otp.is_valid():
            return Response({"detail": "Access code expired. Please request a new one."},
                             status=status.HTTP_400_BAD_REQUEST)

        if otp.otp_code != otp_code:
            otp.attempts += 1
            otp.save(update_fields=["attempts"])
            return Response({"detail": "Incorrect access code."}, status=status.HTTP_400_BAD_REQUEST)

        otp.is_used = True
        otp.save(update_fields=["is_used"])

        token = issue_patient_token(patient)
        return Response({
            "token": token,
            "patient": {
                "mrn": patient.mrn,
                "name": patient.patient_name,
                "gender": patient.gender,
                "age": patient.age,
            },
        })


class MyReportsView(APIView):
    """List completed reports for the authenticated patient."""

    authentication_classes = [PatientTokenAuthentication]
    permission_classes = [IsPatientAuthenticated]

    def get(self, request):
        patient = request.auth
        orders = OrderTransaction.objects.filter(
            patient=patient, order_status=OrderTransaction.STATUS_COMPLETED
        ).order_by("-ordered_at")
        return Response(ReportListSerializer(orders, many=True).data)


class ReportDetailView(APIView):
    """Full result detail for one of the authenticated patient's completed orders."""

    authentication_classes = [PatientTokenAuthentication]
    permission_classes = [IsPatientAuthenticated]

    def get(self, request, pk):
        patient = request.auth
        order = OrderTransaction.objects.filter(
            pk=pk, patient=patient, order_status=OrderTransaction.STATUS_COMPLETED
        ).prefetch_related("results__assay").first()
        if not order:
            return Response({"detail": "Report not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(ReportDetailSerializer(order).data)
