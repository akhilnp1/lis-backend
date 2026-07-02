"""Template URL patterns for results."""
from django.urls import path
from . import views
urlpatterns = [
    path("orders/<int:pk>/report/", views.lab_report_view, name="lab_report"),
    path("results/", views.clinical_result_view, name="clinical_result"),
]
