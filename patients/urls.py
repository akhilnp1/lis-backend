"""Template URL patterns for patients."""
from django.urls import path
from . import views

urlpatterns = [
    path("patients/register/", views.patient_register_view, name="patient_register"),
    path("patients/", views.patient_list_view, name="patient_list"),
    path("patients/<int:pk>/", views.patient_detail_view, name="patient_detail"),
]
