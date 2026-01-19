# pylint: disable=W0613
"""ExtraViews for custom error and CSRF views in Shopfloor settings app."""

import os

from django.conf import settings
from django.db.models import Count
from django.shortcuts import redirect, render

from ...models.WoModels import WorkOrderNumber
from ...services import callBapi


def show_runserver_log(request):
    """Handle requests to show the runserver log file."""

    log_path = os.path.join(settings.BASE_DIR, "runserver_output.log")
    content = "Log file not found."

    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            content = f.read()[-10000:]  # Last 10,000 characters

    return render(request, "show_log.html", {"log_content": content})


def csrf_failure(request, reason=""):
    """Handle CSRF failure by redirecting to ProjectList."""
    return redirect("ProjectList")


def custom_404(request, exception):
    """Handle 404 errors by rendering the custom 404.html template."""
    return render(request, "404.html", status=404)


def Testing(request):
    """Render a testing page or return work order quantity for AJAX POST requests."""

    return render(
        request,
        "404.html",
    )


import requests


def TestBapi(request):
    """Test BAPI call and return the result."""

    plantCode = "2200"
    LV_WONO = "01W5445001"
    LV_WORKCENTER = "FBPR0021"

    try:
        process_input_data = callBapi.call_bapi(
            "ZPP_FM_MATWORKCENTER_DET",
            {
                "PLANT": plantCode,
                # "LV_WONO": LV_WONO,
                # "LV_WORKCENTER": LV_WORKCENTER,
                "LV_FLAG": "T",
            },
        )
        print(process_input_data)

    except requests.exceptions.RequestException:
        pass
    return render(request, "pages/test_bapi.html", {"result": process_input_data})


from datetime import timedelta

import openpyxl
from django.http import HttpResponse
from django.utils import timezone

from ...models.ExtraModels import QmsLogs


def export_qmslogs_excel(request):
    # Calculate the datetime for 3 days ago
    three_days_ago = timezone.now() - timedelta(days=3)

    # Create workbook and sheet
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "QMS Logs"

    # Define headers
    headers = ["Timestamp", "IP", "Level", "Message"]
    ws.append(headers)

    # Filter logs from the last 3 days
    logs = QmsLogs.objects.filter(timestamp__gte=three_days_ago).order_by("-timestamp")

    # Populate rows
    for log in logs:
        ws.append(
            [
                log.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                log.ip,
                log.level,
                log.message,
            ]
        )

    # Prepare response
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="qms_logs_last_3_days.xlsx"'
    wb.save(response)
    return response


from io import BytesIO

import qrcode
from django.core.files.base import ContentFile
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from ...models.OperationModels import ProcessFlow


def regenerate_qr_code(request):
    processflow_id = "dd92627b-b74d-4794-836a-36b700a020a1"
    try:
        pf = ProcessFlow.objects.get(id=processflow_id)

        # Clear existing QR code reference (in case it's pointing to a deleted file)
        pf.qr_code = None

        # Trigger model's save() to regenerate QR
        pf.save()

        return JsonResponse(
            {
                "message": "QR code regenerated and saved via model",
                "operation": pf.operation_name,
                "id": str(pf.id),
                "filename": pf.qr_code.name if pf.qr_code else None,
                "media_url": pf.qr_code.url if pf.qr_code else None,
            }
        )

    except ProcessFlow.DoesNotExist:
        return JsonResponse({"error": "ProcessFlow not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
