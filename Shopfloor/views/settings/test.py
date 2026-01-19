"""Test view for exporting ProcessFlow data to an Excel file in Shopfloor app settings."""

from django.http import HttpResponse
from openpyxl import Workbook

from ...models.OperationModels import ProcessFlow


def export_processflow_excel(request):
    """Export all ProcessFlow data to an Excel file and return as an HTTP response."""
    wb = Workbook()
    ws = wb.active
    ws.title = "ProcessFlow Data"

    headers = ["Part Number", "Operation Name", "Description", "Drawing Part No"]
    ws.append(headers)

    for obj in ProcessFlow.objects.select_related("part").all():
        row = [
            (obj.part.part_number if obj.part else ""),
            obj.operation_name,
            obj.description or "",
            obj.drawing_part_no or "",
        ]
        ws.append(row)

    # Prepare response
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = "attachment; filename=ProcessFlowData.xlsx"
    wb.save(response)
    return response
