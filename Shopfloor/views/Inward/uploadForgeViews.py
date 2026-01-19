"""uploadForgeViews module for Shopfloor Inward app."""

from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from ...models.InvoiceModels import BatchNo, Forging, Invoice


def upload_supplier_report(request):
    """Upload supplier inspection report PDF for a batch."""
    if request.method == "POST":
        try:
            invoice_id = request.POST.get("invoice_id")
            file = request.FILES.get("inspection_file")

            if not invoice_id or not file:
                return JsonResponse(
                    {"error": "Invoice ID or file missing."}, status=400
                )
            if not file.name.endswith(".pdf"):
                return JsonResponse(
                    {"error": "Only PDF files are allowed."}, status=400
                )

            invoice = get_object_or_404(Invoice, id=invoice_id)

            forging_obj, created = Forging.objects.get_or_create(invoice=invoice)
            forging_obj.supplier_inspection_report = file
            forging_obj.supplier_created_by = str(request.user)
            forging_obj.save()

            return JsonResponse(
                {
                    "message": "Supplier inspection report uploaded successfully.",
                    "created": created,
                },
                status=200,
            )

        except (Invoice.DoesNotExist, ValueError, AttributeError) as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method."}, status=405)


def upload_inward_report(request):
    """Upload inward inspection report PDF for a batch."""
    if request.method == "POST":
        try:
            invoice_id = request.POST.get("invoice_id", "").strip()
            file = request.FILES.get("inspection_file")

            if not invoice_id or not file:
                return JsonResponse(
                    {"error": "Invoice ID or file missing."}, status=400
                )

            if not file.name.endswith(".pdf"):
                return JsonResponse(
                    {"error": "Only PDF files are allowed."}, status=400
                )

            invoice = get_object_or_404(Invoice, id=invoice_id)

            forging_obj, created = Forging.objects.get_or_create(invoice=invoice)
            forging_obj.inward_inspection_report = file
            forging_obj.inward_created_by = str(request.user)
            forging_obj.save()

            return JsonResponse(
                {
                    "message": "Inward inspection report uploaded successfully.",
                    "created": created,
                },
                status=200,
            )

        except (Invoice.DoesNotExist, ValueError, AttributeError) as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method."}, status=405)
