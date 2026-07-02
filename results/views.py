"""
results/views.py
Handles result entry and lab report generation.
Results can only be saved when order is In-Lab (rule #7).
Lab report only accessible for Completed orders (rule #8).
"""

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status

from .models import Result
from .serializers import ResultSerializer
from orders.models import OrderTransaction, OrderLine
from accounts.models import UserMaster
from accounts.decorators import clinical_staff


# ---------------------------------------------------------------------------
# Template views
# ---------------------------------------------------------------------------

@clinical_staff
def lab_report_view(request, pk):
    """
    Renders the printable/PDF-ready lab report for a completed order.
    Rule #8: only accessible when order status is Completed.
    Admin, Physician, and Nurse only.
    """
    order = get_object_or_404(OrderTransaction, pk=pk)

    if order.order_status != OrderTransaction.STATUS_COMPLETED:
        from django.contrib import messages
        messages.error(request, "Report is not available. The order must be Completed.")
        return render(request, "lab_report.html", {"order": None, "error": True})

    results = Result.objects.filter(order=order).select_related("assay")
    return render(request, "lab_report.html", {"order": order, "results": results})


@clinical_staff
def clinical_result_view(request):
    """Renders the clinical result view. Admin, Physician, and Nurse only."""
    return render(request, "clinical_result.html")


# ---------------------------------------------------------------------------
# REST API views
# ---------------------------------------------------------------------------

class ResultsAPIView(APIView):
    """
    GET  /api/v1/orders/{pk}/results/ – Retrieve results for an order.
    POST /api/v1/orders/{pk}/results/ – Save results and mark order Completed.

    Enforces rule #7: order must be In-Lab before results can be entered.
    After all results are saved, automatically transitions order to Completed(4).
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        """Return all results for the given order."""
        order = get_object_or_404(OrderTransaction, pk=pk)
        results = Result.objects.filter(order=order).select_related("assay", "entered_by")
        serializer = ResultSerializer(results, many=True)
        return Response(serializer.data)

    def post(self, request, pk):
        """
        Accept a list of result objects and save them.
        Body format: {"results": [{assay: id, result_value: "12.4", flag: "H", ...}]}
        After saving all results → order status advances to Completed.
        """
        order = get_object_or_404(OrderTransaction, pk=pk)

        # Rule #7: block result entry unless order is In-Lab or Completed
        if order.order_status not in (
            OrderTransaction.STATUS_IN_LAB,
            OrderTransaction.STATUS_COMPLETED
        ):
            return Response(
                {"detail": "Results cannot be entered until the sample has reached In-Lab status."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user_master = request.user.user_master
        except UserMaster.DoesNotExist:
            return Response({"detail": "User profile not found."}, status=status.HTTP_403_FORBIDDEN)

        results_data = request.data.get("results", [])
        if not results_data:
            return Response({"detail": "No results provided."}, status=status.HTTP_400_BAD_REQUEST)

        saved_results = []
        errors = []

        for item in results_data:
            item["order"] = order.pk
            item["entered_by"] = user_master.pk
            # Copy normal_range snapshot from assay if not provided
            if not item.get("normal_range"):
                try:
                    from labtests.models import AssayMaster
                    assay = AssayMaster.objects.get(pk=item["assay"])
                    item["normal_range"] = assay.normal_range
                    if not item.get("unit"):
                        item["unit"] = assay.unit
                except Exception:
                    pass

            # Update existing result if present, else create
            existing = Result.objects.filter(order=order, assay_id=item["assay"]).first()
            serializer = ResultSerializer(existing, data=item) if existing else ResultSerializer(data=item)
            if serializer.is_valid():
                saved_results.append(serializer.save())
            else:
                errors.append(serializer.errors)

        if errors:
            return Response({"errors": errors}, status=status.HTTP_400_BAD_REQUEST)

        # Check if ALL order lines now have results → mark Completed
        total_lines = order.lines.count()
        total_results = Result.objects.filter(order=order).count()

        if total_results >= total_lines and total_lines > 0:
            order.order_status = OrderTransaction.STATUS_COMPLETED
            order.save(update_fields=["order_status", "updated_at"])

        return Response(
            {
                "detail": f"{len(saved_results)} result(s) saved.",
                "order_status": order.get_status_label(),
                "results": ResultSerializer(saved_results, many=True).data,
            },
            status=status.HTTP_201_CREATED
        )


class LabReportAPIView(APIView):
    """
    GET /api/v1/orders/{pk}/report/
    Returns structured lab report JSON for a Completed order.
    Rule #8: returns 403 if order is not Completed.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        order = get_object_or_404(OrderTransaction, pk=pk)

        # Rule #8: report only available for Completed orders
        if order.order_status != OrderTransaction.STATUS_COMPLETED:
            return Response(
                {"detail": "Report is not available. The order must be Completed before the report can be viewed."},
                status=status.HTTP_403_FORBIDDEN
            )

        results = Result.objects.filter(order=order).select_related("assay", "entered_by")

        report_data = {
            "order_no": order.order_no,
            "ordered_at": order.ordered_at,
            "patient": {
                "mrn": order.patient.mrn,
                "name": order.patient.patient_name,
                "age": order.patient.age,
                "gender": order.patient.gender,
            },
            "ordered_by": order.ordered_by.full_name if order.ordered_by else "",
            "collected_at": order.collected_at,
            "received_at": order.received_at,
            "results": [
                {
                    "assay_code": r.assay.assay_code,
                    "assay_name": r.assay.assay_name,
                    "result_value": r.result_value,
                    "unit": r.unit,
                    "normal_range": r.normal_range,
                    "flag": r.flag,
                    "remarks": r.remarks,
                }
                for r in results
            ],
        }
        return Response(report_data)
