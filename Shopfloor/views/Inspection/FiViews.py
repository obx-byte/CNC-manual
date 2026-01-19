"""FiViews for handling final inspection (FI) approval workflows."""

import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Max, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateformat import format
from django.views.decorators.csrf import csrf_exempt

from Shopfloor.models.OperationModels import Parameters

from ...models.FiModels import HundredPercentReport, PdrReportData
from ...models.ProjectModels import PartNo
from ...models.WoModels import WorkOrderNumber
from ...utils.createLog import CreateLog


# pylint: disable=R0801
@login_required(login_url="signin")
def FiApprovalData(request, part_id):
    """
    Approve final inspection data for work orders of a given part.
    """

    part = get_object_or_404(PartNo, id=part_id)

    work_orders11 = (
        WorkOrderNumber.objects.select_related("part")
        .filter(part=part_id)
        .filter(hundredpercentinspection__isnull=False)
        .order_by("created_at")
    )

    report = (
        PdrReportData.objects.filter(part=part)
        .values("report")
        .annotate(date=Max("date"))
        .annotate(approval=Max("approval"))
        .order_by("report")
    )

    return render(
        request,
        "Inspection/Fi/Fi-ApprOrder.html",
        {
            "part": part,
            "name": "approveWorkOrders",
            "work_orders11": work_orders11,
            "reports": report,
        },
    )


def PdrApprove(request, part_id, report_no):
    """Approve the Pdr report for that part-report Number"""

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

    first = qs.first()
    workorder = first.workorder

    invoice_no = None

    if workorder and workorder.batch_no:
        invoice = getattr(workorder.batch_no, "invoice", None)
        if invoice:
            invoice_no = invoice.invoice_number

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
        "Inspection/Fi/pdrApproval.html",
        {
            "report_no": report_no,
            "table_data": json.dumps(table_data),
            "part_no": part,
            "invoice_no": invoice_no,
            "processflow": processflow,
        },
    )


@csrf_exempt
def submit_Pdr_approval(request):
    """Submit the Pdr Approval for that PDR Number"""
    if request.method == "POST":
        report_no = request.POST.get("report_no")
        part_id = request.POST.get("part_id")
        approval_status = request.POST.get("approval")
        approved_by = request.POST.get("approved_by")
        invoice_number = request.POST.get("invoice_number")

        PdrReportData.objects.filter(report=report_no, part_id=part_id).update(
            approval=approval_status,
            approved_by=approved_by,
            invoice_number=invoice_number,
        )

        messages.success(
            request, f"Report {report_no} marked as {approval_status} by {approved_by}."
        )

        return redirect("FiApprovalData", part_id=part_id)

    return redirect("home")


def hundredApprove(request, work_order_id):
    """Approve the Hundred Percent Inspection"""
    work_order = get_object_or_404(
        WorkOrderNumber.objects.filter(hundredpercentinspection__isnull=False),
        id=work_order_id,
    )

    inspection = work_order.hundredpercentinspection

    reports = (
        HundredPercentReport.objects.filter(inspection=inspection)
        .filter(
            Q(actual_val__isnull=False, actual_val__gt="")
            | Q(actualStatus__isnull=False, actualStatus__gt="")
        )
        .select_related("processflows")
    )

    if request.method == "POST":
        approved_by = request.POST.get("approved_by")

        for report in reports:
            field_name = f"approval_status_{report.id}"
            if field_name in request.POST:  # checkbox checked
                report.approval = "Approved"
                report.approved_by = approved_by
            else:  # checkbox not checked
                report.approval = "pending"
                report.approved_by = None
            report.save()

        CreateLog(
            request,
            0,
            "Hundred Percent Inspection for WorkOrder"
            f" {work_order.workOrderNumber} Approved by {approved_by}",
        )

        messages.success(request, "Approval statuses updated successfully.")
        return redirect("hundredApprove", work_order_id=work_order.id)

    for r in reports:
        param = (
            Parameters.objects.filter(
                processflow=r.processflows,
                parameter_name=r.parameter_name,
                tear_drop_no=r.tear_drop_no,
            )
            .only("ucl", "lcl")
            .first()
        )
        r.ucl = param.ucl if param else None
        r.lcl = param.lcl if param else None

    return render(
        request,
        "Inspection/Fi/Fi - 100ApprOrder.html",
        {
            "work_order": work_order,
            "inspection": inspection,
            "reports": reports,
        },
    )
