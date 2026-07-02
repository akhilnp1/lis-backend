"""
portal/utils.py
Small helpers for the patient portal: masking contact info, sending OTPs,
and issuing/verifying signed, short-lived patient access tokens.

Token design: we deliberately do NOT reuse SimpleJWT / auth.User here,
because patients don't have staff accounts. Instead we use Django's
built-in cryptographic signer (itsdangerous-style) to produce a compact,
tamper-proof token that just says "this is patient #<id>, issued at <t>".
No extra DB table or dependency needed, and it auto-expires.
"""

from django.conf import settings
from django.core import signing
from django.core.mail import send_mail
from django.utils import timezone

PORTAL_TOKEN_SALT = "lis.portal.patient-token"
PORTAL_TOKEN_MAX_AGE = getattr(settings, "PATIENT_PORTAL_TOKEN_MAX_AGE", 60 * 60 * 24)  # 24h default


def mask_email(email):
    if not email or "@" not in email:
        return None
    name, domain = email.split("@", 1)
    visible = name[:1]
    return f"{visible}{'*' * max(len(name) - 1, 2)}@{domain}"


def mask_phone(phone):
    if not phone or len(phone) < 4:
        return None
    return f"{'*' * (len(phone) - 4)}{phone[-4:]}"


def send_otp(patient, otp_code):
    """
    Deliver the OTP to the patient's registered contact.

    Sends by email if the patient has one on file (uses Django's EMAIL_BACKEND,
    which defaults to printing to the console in dev). For SMS, plug in a real
    gateway (Twilio, MSG91, etc.) where marked below -- this stub only logs it
    so the flow works end-to-end during development.

    Returns a dict describing which channel was used and a masked destination
    safe to show back to the app (never return the OTP itself, and never
    reveal the full email/phone).
    """
    if patient.email:
        try:
            send_mail(
                subject="Your Lab Report Access Code",
                message=(
                    f"Hello {patient.patient_name},\n\n"
                    f"Your one-time access code is: {otp_code}\n"
                    f"It expires in 5 minutes. If you did not request this, "
                    f"you can safely ignore this email.\n"
                ),
                from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@lab.local"),
                recipient_list=[patient.email],
                fail_silently=True,
            )
        except Exception:
            # Never let email failures leak details to the client response.
            pass
        return {"channel": "email", "destination": mask_email(patient.email)}

    if patient.phone:
        # TODO: integrate a real SMS gateway, e.g.:
        #   from twilio.rest import Client
        #   client = Client(settings.TWILIO_SID, settings.TWILIO_AUTH_TOKEN)
        #   client.messages.create(to=patient.phone, from_=settings.TWILIO_FROM,
        #                           body=f"Your lab report access code is {otp_code}")
        print(f"[DEV SMS STUB] OTP {otp_code} for patient {patient.mrn} -> {patient.phone}")
        return {"channel": "sms", "destination": mask_phone(patient.phone)}

    return None


def issue_patient_token(patient):
    """Create a signed token embedding the patient's id and issue time."""
    payload = {"patient_id": patient.id, "issued_at": timezone.now().isoformat()}
    return signing.dumps(payload, salt=PORTAL_TOKEN_SALT)


def verify_patient_token(token):
    """Return the patient_id encoded in the token, or None if invalid/expired."""
    try:
        payload = signing.loads(token, salt=PORTAL_TOKEN_SALT, max_age=PORTAL_TOKEN_MAX_AGE)
        return payload.get("patient_id")
    except signing.BadSignature:
        return None
