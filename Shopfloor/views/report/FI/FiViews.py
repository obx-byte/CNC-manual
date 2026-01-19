"""Final Inspection report views for Shopfloor app."""

import json

from django.db.models import Exists, Max, OuterRef, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateformat import format

from ....models.FiModels import (
    HundredPercentInspection,
    HundredPercentReport,
    PdrReportData,
)
from ....models.OperationModels import Parameters, ProcessFlow
from ....models.ProjectModels import PartNo, ProductionOrderQty
from ....models.WoModels import WorkOrderNumber


# pylint: disable=R0801
def FiPdrList(request):
    """List all parts for FI PDR reports."""
    slug = request.session.get("selected_project_id")
    if not slug:
        return redirect("ProjectList")
    parts = PartNo.objects.filter(qmsproject__slug=slug)
    return render(
        request,
        "Report/FI/Fi-PartList.html",
        {"parts": parts, "name": "pdrlist"},
    )


def FiProductionList(request, part_id):
    """List all production orders for FI reports."""
    slug = request.session.get("selected_project_id")
    if not slug:
        return redirect("ProjectList")
    part = get_object_or_404(PartNo, id=part_id)
    production_id = ProductionOrderQty.objects.filter(part_no=part)
    return render(
        request,
        "Report/FI/Fi-PoList.html",
        {"production_orders": production_id, "name": "ReportForFiProduction"},
    )


def _get_valid_work_orders(work_orders):
    """Get valid work orders and max entries for FI reports."""
    valid_work_orders = {}
    work_order_max_entries = {}
    table_headers = []
    for work_order in work_orders:
        if work_order.finalInspectionData:
            max_entries = 0
            for operation_data in work_order.finalInspectionData.values():
                for tear_drop_data in operation_data.values():
                    for results in tear_drop_data.values():
                        if any(
                            r.get("actual_val") or r.get("actualStatus")
                            for r in results
                        ):
                            max_entries = max(max_entries, len(results))
            if max_entries > 0:
                valid_work_orders[work_order.workOrderNumber] = work_order
                work_order_max_entries[work_order.workOrderNumber] = max_entries
                table_headers.extend([f"{work_order.workOrderNumber}"] * max_entries)
    return valid_work_orders, work_order_max_entries, table_headers


def _get_parameter_results(parameter, final_inspection, max_entries):
    """Extract parameter results for a work order."""
    parameter_results = []
    for operation_data in final_inspection.values():
        if parameter.parameter_name in operation_data:
            if parameter.tear_drop_no in operation_data[parameter.parameter_name]:
                parameter_results = operation_data[parameter.parameter_name][
                    parameter.tear_drop_no
                ]
    results = []
    for i in range(max_entries):
        if i < len(parameter_results):
            results.append(parameter_results[i])
        else:
            results.append({})
    return results


# def FiLayoutReport(request, part_id):
#     """Generate FI Layout Report for a part."""
#     part = PartNo.objects.get(id=part_id)

#     work_orders = WorkOrderNumber.objects.filter(part=part)
#     processflow = ProcessFlow.objects.filter(part=part, fiStatus=True)
#     parameters = Parameters.objects.filter(processflow__in=processflow)
#     valid_work_orders, work_order_max_entries, table_headers = _get_valid_work_orders(
#         work_orders
#     )

#     invoices = []

#     for work_order in valid_work_orders.values():
#         batch = work_order.batch_no
#         if batch and batch.invoice:
#             invoices.append(batch.invoice)

#     # 2. Remove duplicates
#     unique_invoices = list({inv.id: inv for inv in invoices}.values())

#     # 3. Choose one invoice to display
#     selected_invoice = None
#     if len(unique_invoices) == 1:
#         selected_invoice = unique_invoices[0]
#     elif len(unique_invoices) > 1:
#         # Get latest based on invoice_date
#         selected_invoice = max(unique_invoices, key=lambda inv: inv.invoice_date)

#     table_rows = []
#     for parameter in parameters:
#         row = {
#             "parameter_name": parameter.parameter_name,
#             "tear_drop_no": parameter.tear_drop_no,
#             "usl": parameter.ucl,
#             "lsl": parameter.lcl,
#             "method_of_inspection": parameter.method_of_inspection,
#             "critical_parameter_type": parameter.critical_parameter_type,
#             "results": [],
#             "CurrentStatus": "OK",
#             "Remarks": "",
#         }
#         has_valid_data = False
#         for work_order_number, work_order in valid_work_orders.items():
#             final_inspection = work_order.finalInspectionData
#             max_entries = work_order_max_entries.get(work_order_number, 1)
#             results = _get_parameter_results(parameter, final_inspection, max_entries)
#             for result in results:
#                 actual_val = result.get("actual_val")
#                 actual_status = result.get("actualStatus")
#                 if actual_val:
#                     row["results"].append(actual_val)
#                     has_valid_data = True
#                     try:
#                         actual_val_f = float(actual_val)
#                         if actual_val_f < parameter.lcl or actual_val_f > parameter.ucl:
#                             row["CurrentStatus"] = "Not OK"
#                     except (ValueError, TypeError):
#                         pass
#                 elif actual_status:
#                     row["results"].append(actual_status)
#                     has_valid_data = True
#                     if actual_status == "NOT OK":
#                         row["CurrentStatus"] = "Not OK"
#                 else:
#                     row["results"].append("")
#         if has_valid_data:
#             table_rows.append(row)
#     context = {
#         "table_headers": table_headers,
#         "table_rows": table_rows,
#         "part": part,
#         "name": "layoutReport",
#         "invoice": selected_invoice,  # ✅ for the template
#     }
#     return render(request, "Report/FI/Fi - LayoutReport.html", context)


def FiLayoutReport(request, part_id):
    """Get Fi Layout for that part"""

    part = get_object_or_404(PartNo, id=part_id)

    part = get_object_or_404(PartNo, id=part_id)

    report = (
        PdrReportData.objects.filter(part=part, approval="approved")
        .values("report", "invoice_number")
        .annotate(date=Max("date"))
        .order_by("report")
    )

    return render(request, "Report/FI/pdrList.html", {"part": part, "reports": report})


def report_detail(request, part_id, report_no):
    """Get report detail for that part - report No"""

    part = get_object_or_404(PartNo, id=part_id)

    qs = PdrReportData.objects.filter(
        part=part,
        report=report_no,
    ).order_by("date", "time")

    if not qs.exists():
        return render(
            request,
            "Inspection/Fi/pdrApproval.html",
            {
                "report_no": report_no,
                "data": [],
                "part_no": part.part_number,
                "invoice_no": None,
            },
        )

    first_record = qs.first()

    invoice_number = first_record.invoice_number if first_record else None
    approved_by = first_record.approved_by if first_record else None

    # 🔹 Fetch parameters in one query
    param_map = {
        (p.processflow_id, p.parameter_name): p
        for p in Parameters.objects.filter(
            processflow__in=[obj.processflows for obj in qs],
            parameter_name__in=[obj.parameter_name for obj in qs],
        )
    }

    processflow = (
        qs.first().processflows if qs.first() and qs.first().processflows else "-"
    )

    enriched_data = []
    for item in qs:
        param = param_map.get((item.processflows_id, item.parameter_name))

        enriched_data.append(
            {
                "item": item,
                "ucl": param.ucl if param else None,
                "lcl": param.lcl if param else None,
                "method_of_inspection": param.method_of_inspection if param else None,
                "workorder_no": (
                    item.workorder.workOrderNumber if item.workorder else None
                ),
                "processflow": (
                    item.processflows.operation_name if item.processflows else None
                ),
            }
        )

    table_data = []

    current_piece = 1
    MAX_PIECES = 5

    current_piece_params = set()

    for row in enriched_data:
        item = row["item"]
        param_name = item.parameter_name

        # 🔥 If parameter repeats in same piece, start next piece
        if param_name in current_piece_params and current_piece < MAX_PIECES:
            current_piece += 1
            current_piece_params = set()  # reset for new piece

        current_piece_params.add(param_name)

        table_data.append(
            {
                "workorder_no": row["workorder_no"] or "-",
                "date": format(item.date, "Y-m-d") if item.date else "",
                "time": format(item.time, "H:i") if item.time else "",
                "shift": item.shift or "-",
                "employee": item.employee_code or "-",
                "tear_drop": item.tear_drop_no or "-",
                "parameter": param_name or "-",
                "method": row["method_of_inspection"] or "-",
                "ucl": row["ucl"] if row["ucl"] is not None else "-",
                "lcl": row["lcl"] if row["lcl"] is not None else "-",
                "value": item.actualVal or "-",
                "status": item.status or "",
                "actualStatus": item.actualStatus or "",
                # ✅ correct piece assignment
                "piece_no": current_piece,
                "piece_color": current_piece - 1,
            }
        )

    return render(
        request,
        "Report/FI/pdrreport.html",
        {
            "report_no": report_no,
            "table_data": json.dumps(table_data),
            "part_no": part,
            "processflow": processflow,
            "invoice_number": invoice_number,
            "approved_by": approved_by,
        },
    )


def HundredInspectionWO(request, part_id):
    """Display work orders with 100% inspection for a part."""
    slug = request.session.get("selected_project_id")

    if not slug:
        return redirect("ProjectList")

    # Filter only WorkOrders that have a related HundredPercentInspection
    inspections = HundredPercentInspection.objects.filter(workorder=OuterRef("pk"))

    work_orders = (
        WorkOrderNumber.objects.filter(
            part__qmsproject__slug=slug,
            part=part_id,
        )
        .annotate(has_inspection=Exists(inspections))
        .filter(has_inspection=True)
        .select_related("part", "part__qmsproject")
        .order_by("created_at")
    )

    return render(
        request,
        "Report/FI/Fi - 100inspWo.html",
        {
            "work_orders": work_orders,
        },
    )


def inspection_report_view(request, work_order_id):
    """Render 100% inspection report for a work order with actual values only."""
    workorder = get_object_or_404(WorkOrderNumber, id=work_order_id)
    inspection = get_object_or_404(HundredPercentInspection, workorder=workorder)

    reports = (
        HundredPercentReport.objects.filter(inspection=inspection)
        .filter(
            Q(actual_val__isnull=False, actual_val__gt="")
            | Q(actualStatus__isnull=False, actualStatus__gt="")
        )
        .order_by("date", "time")
    )

    # Build lookup for parameters (by param name + processflow ID)
    param_lookup = {
        (p.parameter_name, p.processflow_id): p
        for p in Parameters.objects.filter(processflow__part=workorder.part)
    }

    # Enrich each report with UCL, LCL, and Mean
    for report in reports:
        key = (report.parameter_name, report.processflows_id)
        param = param_lookup.get(key)
        report.ucl = param.ucl if param else None
        report.lcl = param.lcl if param else None
        report.mean = param.mean if param else None

    return render(
        request,
        "Report/FI/Fi - 100InspReport.html",
        {
            "workorder": workorder,
            "inspection": inspection,
            "reports": reports,
            "work_order": workorder,
        },
    )
