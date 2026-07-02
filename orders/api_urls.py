"""Order API URL patterns – mounted at /api/v1/orders/."""
from django.urls import path
from .views import (
    OrderListCreateAPIView, OrderDetailAPIView,
    OrderCollectAPIView, OrderReceiveAPIView,
)
from results.views import ResultsAPIView, LabReportAPIView

urlpatterns = [
    path("", OrderListCreateAPIView.as_view(), name="api_orders"),
    path("<int:pk>/", OrderDetailAPIView.as_view(), name="api_order_detail"),
    path("<int:pk>/collect/", OrderCollectAPIView.as_view(), name="api_order_collect"),
    path("<int:pk>/receive/", OrderReceiveAPIView.as_view(), name="api_order_receive"),
    path("<int:pk>/results/", ResultsAPIView.as_view(), name="api_order_results"),
    path("<int:pk>/report/", LabReportAPIView.as_view(), name="api_order_report"),
]
