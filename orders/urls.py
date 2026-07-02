"""Template URL patterns for orders."""
from django.urls import path
from . import views
urlpatterns = [
    path("orders/entry/", views.order_entry_view, name="order_entry"),
    path("orders/phlebotomist/", views.phlebotomist_worklist_view, name="phlebotomist_worklist"),
    path("orders/technician/", views.technician_worklist_view, name="technician_worklist"),
]
