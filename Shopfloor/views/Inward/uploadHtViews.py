"""uploadHtViews module for Shopfloor Inward app."""

import traceback

from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from Shopfloor.utils.createLog import CreateLog

from ...models.InvoiceModels import HeatTreatment


# pylint: disable=R0801
def upload_supplierInspection_report(request):
    """Upload supplier inspection report PDF for a heat treatment."""
    if request.method == "POST":
        try:
            heat_id = request.POST.get("heat_id")
            file = request.FILES.get("inspection_file")

            if not heat_id or not file:
                return JsonResponse({"error": "HEAT ID or file missing."}, status=400)

            if not file.name.endswith(".pdf"):
                return JsonResponse(
                    {"error": "Only PDF files are allowed."}, status=400
                )

            heat_treatment = get_object_or_404(HeatTreatment, id=heat_id)

            heat_treatment.supplier_inspection_report = file
            heat_treatment.supplier_created_by = str(request.user)
            heat_treatment.save()

            return JsonResponse(
                {
                    "message": "Supplier Inspection Report uploaded successfully.",
                },
                status=200,
            )
        except:
            CreateLog(request, 1, traceback.format_exc())
            return JsonResponse({"error": "Something Went Wrong"}, status=500)

    return JsonResponse({"error": "Invalid request method."}, status=405)


def upload_InwardInspection_report(request):
    """Upload inward inspection report PDF for a heat treatment."""
    if request.method == "POST":
        try:
            heat_id = request.POST.get("heat_id")
            file = request.FILES.get("inspection_file")

            if not heat_id or not file:
                return JsonResponse({"error": "HEAT ID or file missing."}, status=400)

            if not file.name.endswith(".pdf"):
                return JsonResponse(
                    {"error": "Only PDF files are allowed."}, status=400
                )

            heat_treatment = get_object_or_404(HeatTreatment, id=heat_id)

            heat_treatment.inward_inspection_report = file
            heat_treatment.inward_created_by = str(request.user)
            heat_treatment.save()

            return JsonResponse(
                {
                    "message": "Inward Inspection Report uploaded successfully.",
                },
                status=200,
            )

        except:
            CreateLog(request, 1, traceback.format_exc())

            return JsonResponse({"error": "Something Went Wrong"}, status=500)

    return JsonResponse({"error": "Invalid request method."}, status=405)
