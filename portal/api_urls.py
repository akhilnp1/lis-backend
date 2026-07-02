"""Patient portal API routes -- mounted at /api/v1/portal/."""
from django.urls import path
from .views import RequestOTPView, VerifyOTPView, MyReportsView, ReportDetailView

urlpatterns = [
    path("request-otp/", RequestOTPView.as_view(), name="portal_request_otp"),
    path("verify-otp/", VerifyOTPView.as_view(), name="portal_verify_otp"),
    path("reports/", MyReportsView.as_view(), name="portal_my_reports"),
    path("reports/<int:pk>/", ReportDetailView.as_view(), name="portal_report_detail"),
]
