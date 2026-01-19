"""uploadRmViews module for Shopfloor Inward app."""

from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from ...models.InvoiceModels import RawMaterial


# pylint: disable=R0801
def upload_supplierMiltc_report(request):
    """Upload supplier MILTC report PDF for a raw material."""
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

            rawMaterial = get_object_or_404(RawMaterial, id=heat_id)

            rawMaterial.supplier_MILTC = file
            rawMaterial.supplier_created_by = str(request.user)
            rawMaterial.save()

            return JsonResponse(
                {
                    "message": "Supplier Miltc report uploaded successfully.",
                },
                status=200,
            )

        except (RawMaterial.DoesNotExist, ValueError, AttributeError) as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method."}, status=405)


def upload_InwardDimension_report(request):
    """Upload inward dimension inspection report PDF for a raw material."""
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

            rawMaterial = get_object_or_404(RawMaterial, id=heat_id)

            rawMaterial.inward_dimension_inspection = file
            rawMaterial.inward_created_by = str(request.user)
            rawMaterial.save()

            return JsonResponse(
                {
                    "message": "Supplier Miltc report uploaded successfully.",
                },
                status=200,
            )

        except (RawMaterial.DoesNotExist, ValueError, AttributeError) as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method."}, status=405)


def upload_ExternalLab_report(request):
    """Upload external lab report PDF for a raw material."""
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

            rawMaterial = get_object_or_404(RawMaterial, id=heat_id)

            rawMaterial.external_lab = file
            rawMaterial.external_created_by = str(request.user)
            rawMaterial.save()

            return JsonResponse(
                {
                    "message": "Supplier Miltc report uploaded successfully.",
                },
                status=200,
            )

        except (RawMaterial.DoesNotExist, ValueError, AttributeError) as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method."}, status=405)


def upload_InternalLab_report(request):
    """Upload internal lab report PDF for a raw material."""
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

            rawMaterial = get_object_or_404(RawMaterial, id=heat_id)

            rawMaterial.internal_lab = file
            rawMaterial.internal_created_by = str(request.user)
            rawMaterial.save()

            return JsonResponse(
                {
                    "message": "Supplier Miltc report uploaded successfully.",
                },
                status=200,
            )

        except (RawMaterial.DoesNotExist, ValueError, AttributeError) as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method."}, status=405)
