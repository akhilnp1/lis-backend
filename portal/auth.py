"""
portal/auth.py
Custom DRF authentication for the patient-facing endpoints. Staff endpoints
elsewhere in the project keep using SimpleJWT (accounts.User); patients use
this lightweight, separate scheme so the two audiences can never be confused
or share a login surface.

Expected header: Authorization: Patient <token>
"""

from rest_framework import authentication, exceptions, permissions
from patients.models import PatientMaster
from .utils import verify_patient_token


class PatientTokenAuthentication(authentication.BaseAuthentication):
    keyword = "Patient"

    def authenticate(self, request):
        auth_header = authentication.get_authorization_header(request).split()
        if not auth_header or auth_header[0].decode() != self.keyword:
            return None  # let other authenticators (or AnonymousUser) handle it

        if len(auth_header) != 2:
            raise exceptions.AuthenticationFailed("Invalid patient token header.")

        token = auth_header[1].decode()
        patient_id = verify_patient_token(token)
        if patient_id is None:
            raise exceptions.AuthenticationFailed("Access code expired or invalid. Please log in again.")

        try:
            patient = PatientMaster.objects.get(pk=patient_id, status="Active")
        except PatientMaster.DoesNotExist:
            raise exceptions.AuthenticationFailed("Patient record not found.")

        # request.user stays AnonymousUser (patients aren't auth.User rows);
        # the patient record is attached separately for views to use.
        return (None, patient)


class IsPatientAuthenticated(permissions.BasePermission):
    """Grants access only when PatientTokenAuthentication resolved a patient."""

    def has_permission(self, request, view):
        return getattr(request, "auth", None) is not None and isinstance(request.auth, PatientMaster)
