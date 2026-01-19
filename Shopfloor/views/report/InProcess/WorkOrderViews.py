"""WorkOrderViews module for work order-wise in-process reports."""

import json
import time
from datetime import datetime, timedelta
from urllib import request

import pytz
from django.contrib.auth.decorators import login_required
from django.db.models import Exists, OuterRef
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date

from Shopfloor.models.OperationModels import ProcessFlow

from ....models.WoModels import ParameterControlEntry, WorkOrderNumber


@login_required(login_url="signin")
def filter_part(request):
    """Render only the HTMl page. Data loads via DataTables Ajax."""
    slug = request.session.get("selected_project_id")
    if not slug:
        return redirect("ProjectList")

    return render(
        request,
        "Report/InProcess/WoWise/InProcess - WoList.html",
        {"name": "filter_part"},
    )


@login_required(login_url="signin")
def filter_part_ajax(request):
    """Return JSON paginated work order data for DataTables including processflow status."""

    slug = request.session.get("selected_project_id")

    start_date_str = request.GET.get("start_date")
    end_date_str = request.GET.get("end_date")

    start_date = None
    end_date = None

    # DataTables parameters
    draw = int(request.GET.get("draw", 1))
    start = int(request.GET.get("start", 0))
    length = int(request.GET.get("length", 10))
    search_value = request.GET.get("search[value]", "")

    # EXISTS subquery for performance
    pce_exists = ParameterControlEntry.objects.filter(
        workorder_id=OuterRef("pk"),
        workorder__part__qmsproject__slug=slug,
    )

    # Base queryset
    qs = (
        WorkOrderNumber.objects.filter(part__qmsproject__slug=slug)
        .annotate(has_pce=Exists(pce_exists))
        .filter(has_pce=True)
        .select_related("batch_no", "part")
        .order_by("created_at")
    )

    if start_date_str:
        start_date = parse_date(start_date_str)

    if end_date_str:
        end_date = parse_date(end_date_str)

    # Apply filters safely
    if start_date and end_date:
        qs = qs.filter(
            created_at__gte=start_date, created_at__lt=end_date + timedelta(days=1)
        )
    elif start_date:
        qs = qs.filter(created_at__date__gte=start_date)
    elif end_date:
        qs = qs.filter(created_at__date__lte=end_date)

    total_records = qs.count()

    # Search
    if search_value:
        qs = qs.filter(workOrderNumber__icontains=search_value)

    filtered_count = qs.count()

    # Pagination
    qs = qs[start : start + length]

    # Prepare JSON Data
    data = []

    for wo in qs:

        # Get all processes belonging to the same part
        processflows = (
            ProcessFlow.objects.filter(part=wo.part)
            .exclude(qc=False, fiStatus=True)
            .order_by("created_at")
        )

        # Prepare status list
        process_status_list = []

        for pf in processflows:

            # Check if PCE exists for this WO + ProcessFlow
            is_completed = ParameterControlEntry.objects.filter(
                workorder=wo, parameter__processflow=pf
            ).exists()

            process_status_list.append(
                {
                    "process": pf.operation_name,
                    "status": "Completed" if is_completed else "Pending",
                }
            )

        # Append row to DataTables
        data.append(
            [
                wo.workOrderNumber,
                wo.batch_no.batch_no if wo.batch_no else "",
                wo.perWorkOrderQuantity,
                # json.dumps(
                #     process_status_list
                # ),  # 👈 send processflow data as JSON string
                f'<a href="/FunWorkOrderReport/{wo.id}" class="button1">View Report</a>',
            ]
        )

    return JsonResponse(
        {
            "draw": draw,
            "recordsTotal": total_records,
            "recordsFiltered": filtered_count,
            "data": data,
        }
    )


def format_to_12_hour(time_obj):
    if not time_obj:
        return ""  # or return None if you want
    return time_obj.strftime("%I.%M %p").lower().lstrip("0")


@login_required(login_url="signin")
def FunWorkOrderReport(request, work_order_id):

    work_order = get_object_or_404(WorkOrderNumber, id=work_order_id)
    part = work_order.part
    process_flows = part.processflow.all() if part else []
    part_number = part.part_number if part else "N/A"

    pcd_qs = (
        ParameterControlEntry.objects.filter(workorder=work_order)
        .select_related("parameter", "processflow")
        .order_by("date", "time")
    )

    print(pcd_qs)

    all_entries = []
    for row in pcd_qs:

        # ✅ SAFE time conversion
        if isinstance(row.time, str):
            try:
                time_part = datetime.strptime(row.time, "%H:%M:%S").time()
            except ValueError:
                time_part = datetime.strptime(row.time, "%I:%M %p").time()

        else:
            time_part = row.time

        entry_datetime = datetime.combine(row.date, time_part)

        entry_dict = {
            "date": row.date.strftime("%Y-%m-%d"),
            "time": time_part.strftime("%I:%M %p"),
            "shift": row.shift,
            "employee_code": row.employee_code,
            "InspectionType": row.InspectionType,
            "frequency": row.frequency,
            "actualVal": row.actualVal,
            "status": row.status,
            "actualStatus": row.actualStatus,
            "machineNumber": row.machineNumber,
            "abnormal_situation": row.abnormal_situation,
            "inspection_id": row.approved_by,
            "inspection_date": row.inspection_date,
            "inspection_time": (
                format_to_12_hour(row.inspection_time) if row.inspection_time else ""
            ),
        }

        all_entries.append(
            {
                "entry": entry_dict,
                "parameter": row.parameter,
                "process": row.processflow,
                "entry_datetime": entry_datetime,
            }
        )

    context = {
        "work_order": work_order,
        "part_number": part_number,
        "process_flows": process_flows,
        "all_entries": all_entries,
        "name": "Workorder-Report",
    }

    return render(
        request,
        "Report/InProcess/WoWise/InProcess - WoDetail.html",
        context,
    )
