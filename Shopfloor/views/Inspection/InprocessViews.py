"""InprocessViews for handling in-process inspection approval workflows."""

import traceback
from datetime import datetime

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db.models import Exists, F, OuterRef, Q
from django.db.models import Value as V
from django.db.models.functions import Concat
from django.shortcuts import get_object_or_404, redirect, render

from Accounts.models import Employee

from ...models.OperationModels import Parameters, ProcessFlow
from ...models.WoModels import ParameterControlEntry, WorkOrderNumber
from ...utils.createLog import CreateLog


@login_required(login_url="signin")
def ApprovalOrderList(request, part_id, process_id):
    processflow = get_object_or_404(ProcessFlow, id=process_id)

    base_qs = WorkOrderNumber.objects.filter(part=part_id)

    # ✅ Check if at least ONE ParameterControlEntry exists for the WorkOrder
    param_entry_exists = ParameterControlEntry.objects.filter(workorder=OuterRef("pk"))

    # ✅ Check if any APPROVAL exists
    approved_exists = ParameterControlEntry.objects.filter(
        workorder=OuterRef("pk"), approved_by__isnull=False
    )

    work_orders = (
        base_qs.annotate(
            has_param_entries=Exists(param_entry_exists),
            has_approved=Exists(approved_exists),
        )
        .filter(
            has_param_entries=True,  # ✅ MUST have ParameterControlEntry
            has_approved=False,  # ✅ MUST NOT be approved
        )
        .order_by("-created_at")
    )

    return render(
        request,
        "Inspection/Inprocess/Insp-Wolist.html",
        {
            "work_orders": work_orders,
            "name": "approvalOrderList",
            "processflow": processflow,
        },
    )


def process_approval(request, work_order, processflow):
    try:
        approved_by = request.POST.get("approved_by")
        parameters = request.POST.getlist("parameters[]")

        approval_map = {
            p.split("|")[0]: request.POST.get(f"approval_status_{p.split('|')[0]}")
            == "on"
            for p in parameters
        }

        now_dt = datetime.now()

        for param_name, approve in approval_map.items():
            ParameterControlEntry.objects.filter(
                workorder=work_order,
                processflow=processflow,
                parameter__parameter_name=param_name,
            ).update(
                approved_by=approved_by,
                approval="Approved" if approve else "Rejected",
                inspection_date=now_dt.date(),
                inspection_time=now_dt.time(),
            )

        CreateLog(
            request,
            0,
            f"Approved by {approved_by} for WorkOrder {work_order.workOrderNumber}",
        )

    except Exception:
        CreateLog(request, 2, traceback.format_exc())

    return redirect(
        "approvalList", part_id=work_order.part.id, process_id=processflow.id
    )


@login_required(login_url="signin")
def ApproveWorkOrder(request, workorder_id, process_id):
    work_order = get_object_or_404(WorkOrderNumber, id=workorder_id)
    processflow = get_object_or_404(ProcessFlow, id=process_id)

    limit_map = {
        f"{p.parameter_name}|{p.tear_drop_no}": {"ucl": p.ucl, "lcl": p.lcl}
        for p in Parameters.objects.filter(processflow=processflow)
    }

    pcd_entries = (
        ParameterControlEntry.objects.filter(
            workorder=work_order,
            processflow=processflow,
        )
        .select_related("parameter")
        .order_by("date", "time", "frequency")
    )

    grouped = {}

    for entry in pcd_entries:
        # If these are DateField/TimeField, str() will show them nicely.
        # If they are CharField, this will just reuse the stored text.
        date_key = str(entry.date)
        time_key = str(entry.time)

        if date_key not in grouped:
            grouped[date_key] = {}

        if time_key not in grouped[date_key]:
            grouped[date_key][time_key] = []

        grouped[date_key][time_key].append(entry)

        print(grouped)  # Debugging line to check the structure of grouped data

    if request.method == "POST":
        return process_approval(request, work_order, processflow)

    return render(
        request,
        "Inspection/Inprocess/Insp-ApproveOrder.html",
        {
            "work_order": work_order,
            "grouped": grouped,
            "limit_map": limit_map,
            "process_id": processflow,
        },
    )
