"""Patient API URL patterns – mounted at /api/v1/patients/."""
from django.urls import path
from .views import PatientListCreateAPIView, PatientDetailAPIView

urlpatterns = [
    path("", PatientListCreateAPIView.as_view(), name="api_patients"),
    path("<int:pk>/", PatientDetailAPIView.as_view(), name="api_patient_detail"),
]
