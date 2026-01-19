"""PartWiseViews module for part-wise in-process reports."""

#  --------------------- Part Number Wise -------------------
import datetime

import pytz
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from ....models.OperationModels import Parameters, ProcessFlow
from ....models.ProjectModels import PartNo
from ....models.WoModels import ParameterControlEntry


# pylint: disable=R0801
@login_required(login_url="signin")
def ReportForParts(request):
    """List all parts for the selected project for part-wise in-process reports."""

    slug = request.session.get("selected_project_id")
    if not slug:
        return redirect("ProjectList")

    parts = PartNo.objects.filter(qmsproject__slug=slug).order_by("created_at")
    return render(
        request,
        "Report/InProcess/PartNumberWise/Inprocess-parts.html",
        {
            "parts": parts,
            "name": "PartWise - Operation,Parameters",
        },
    )


@login_required(login_url="signin")
def OperationsReport(request, part_id):
    """List all process flows for a given part for part-wise reports."""

    part = get_object_or_404(PartNo, id=part_id)

    processflows = (
        ProcessFlow.objects.filter(part=part)
        .exclude(fiStatus=True)
        .order_by("created_at")
    )

    return render(
        request,
        "Report/InProcess/PartNumberWise/Inprocess - ProcessList.html",
        {
            "part": part,
            "processflows": processflows,
            "name": "PartWise - OperationList",
        },
    )


def ParametersReport(request, part_id):
    """List all parameters for a given part for part-wise reports."""

    part = get_object_or_404(PartNo, id=part_id)

    processflows = (
        ProcessFlow.objects.filter(part=part)
        .exclude(fiStatus=True, qc=False)
        .order_by("created_at")
    )

    parameters = Parameters.objects.filter(processflow__in=processflows).select_related(
        "processflow"
    )

    return render(
        request,
        "Report/InProcess/PartNumberWise/Inprocess - ParametersList.html",
        {
            "part": part,
            "processflows": processflows,
            "parameters": parameters,
            "name": "PartWise - ParametersList",
        },
    )


def format_to_12_hour(time_obj):
    if not time_obj:
        return ""  # or return None if you want
    return time_obj.strftime("%I.%M %p").lower().lstrip("0")


def normalize_time(value):
    """
    Accepts:
    - datetime.time
    - 'HH:MM:SS'
    - 'HH:MM AM'
    Returns datetime.time or None
    """
    if not value:
        return None

    # ✅ correct: datetime.time is now a TYPE
    if isinstance(value, datetime.time):
        return value

    if isinstance(value, str):
        for fmt in ("%H:%M:%S", "%I:%M %p"):
            try:
                return datetime.datetime.strptime(value, fmt).time()
            except ValueError:
                continue

    return None


@login_required(login_url="signin")
def ProcessFlowReportDetail(request, processflow_id):

    processflow = get_object_or_404(ProcessFlow, id=processflow_id)
    part = processflow.part
    parameters = Parameters.objects.filter(processflow=processflow)

    values = []

    # ✅ ✅ ✅ NORMAL PAGE RENDER (FIRST LOAD)
    if request.method == "GET":
        return render(
            request,
            "Report/InProcess/PartNumberWise/Inprocess - ProcessDetail.html",
            {
                "processflow": processflow,
                "part": part,
                "values": values,
                "parameters": parameters,
                "name": "PartWise - OperationDetail",
            },
        )

    # ✅ ✅ ✅ BELOW IS YOUR EXISTING FILTER LOGIC (UNCHANGED)
    filter_start_date = request.POST.get("start_date")
    filter_end_date = request.POST.get("end_date")
    filtered_shift = request.POST.get("shift")

    start_date = (
        datetime.datetime.strptime(filter_start_date, "%Y-%m-%d").date()
        if filter_start_date
        else None
    )
    end_date = (
        datetime.datetime.strptime(filter_end_date, "%Y-%m-%d").date()
        if filter_end_date
        else None
    )

    pcd_qs = (
        ParameterControlEntry.objects.filter(processflow=processflow)
        .select_related("workorder", "parameter", "processflow")
        .order_by("date", "time")  # ✅ DB ORDER
    )

    if start_date and end_date:
        pcd_qs = pcd_qs.filter(date__range=(start_date, end_date))

    if filtered_shift:
        pcd_qs = pcd_qs.filter(shift=filtered_shift)

    for entry in pcd_qs:

        param = entry.parameter
        parsed_time = normalize_time(entry.time)

        values.append(
            {
                "date": entry.date.strftime("%Y-%m-%d"),
                "time": format_to_12_hour(parsed_time) if parsed_time else "",
                "shift": entry.shift,
                "frequency": entry.frequency,
                "machineNumber": entry.machineNumber,
                "employee_code": entry.employee_code,
                "inspection_id": entry.approved_by,
                "inspection_date": entry.inspection_date,
                "inspection_time": (
                    format_to_12_hour(entry.inspection_time)
                    if entry.inspection_time
                    else ""
                ),
                "InspectionType": entry.InspectionType,
                "abnormal_situation": entry.abnormal_situation,
                "actualVal": entry.actualVal,
                "status": entry.status,
                "actualStatus": entry.actualStatus,
                "ucl": (
                    param.ucl if param.inspection_type in ["ShopFloor", "Lab"] else None
                ),
                "lcl": (
                    param.lcl if param.inspection_type in ["ShopFloor", "Lab"] else None
                ),
                "tear_drop_no": param.tear_drop_no,
                "parameter_type": param.inspection_type,
                "parameter_name": param.parameter_name,
                "method_of_inspection": param.method_of_inspection,
                "work_order_number": entry.workorder.workOrderNumber,
                "entry_datetime": datetime.datetime.combine(
                    entry.date, parsed_time
                ).isoformat(),
            }
        )

    # ✅ ✅ ✅ SAME FINAL SORT YOU ALREADY HAD
    values.sort(
        key=lambda x: (
            x["shift"],
            x["frequency"] or 0,
            x["entry_datetime"],
        )
    )

    # ✅ ✅ ✅ SAME FREQUENCY COLOR LOGIC YOU HAD
    color_classes = ["bg-light-blue", "bg-light-green", "bg-light-yellow"]
    last_frequency = None
    color_index = -1

    for row in values:
        freq = row.get("frequency")
        if freq != last_frequency:
            color_index += 1
            last_frequency = freq
        row["frequency_color_class"] = color_classes[color_index % 3]

    distinct_frequency_count = len(
        {(v["date"], v["shift"], v["frequency"]) for v in values if v["frequency"]}
    )

    return JsonResponse(
        {
            "success": True,
            "data": values,
            "total": len(values),
            "TotalPieces": distinct_frequency_count,
        }
    )


# pylint: disable=R0801
@login_required(login_url="signin")
def ParametersReportDetail(request, parameter_id):
    """Display details of a specific parameter for a part using ParameterControlEntry."""

    parameter = get_object_or_404(Parameters, id=parameter_id)
    part = parameter.processflow.part

    parameter_name = parameter.parameter_name
    parameter_type = parameter.inspection_type

    ucl = parameter.ucl if parameter_type in ["ShopFloor", "Lab"] else None
    lcl = parameter.lcl if parameter_type in ["ShopFloor", "Lab"] else None
    mean = parameter.mean if parameter_type in ["ShopFloor", "Lab"] else None

    kolkata_tz = pytz.timezone("Asia/Kolkata")

    # ✅ Get all DB rows instead of JSON
    pcd_qs = (
        ParameterControlEntry.objects.filter(
            workorder__part=part,
            processflow=parameter.processflow,
            parameter=parameter,
        )
        .select_related("workorder")
        .order_by("date", "time")
    )

    values = []

    for row in pcd_qs:

        # ✅ SAFE TIME CONVERSION (string or time)
        if isinstance(row.time, str):
            try:
                time_part = datetime.datetime.strptime(row.time, "%H:%M:%S").time()
            except ValueError:
                try:
                    time_part = datetime.datetime.strptime(row.time, "%I:%M %p").time()
                except ValueError:
                    time_part = datetime.time(0, 0)
        else:
            time_part = row.time

        entry_datetime = kolkata_tz.localize(
            datetime.datetime.combine(row.date, time_part)
        )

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
        }

        values.append(
            {
                "entry": entry_dict,
                "work_order": row.workorder,
                "entry_datetime": entry_datetime,
                "actual_val": (
                    float(row.actualVal) if row.actualVal is not None else None
                ),
                "actual_status": row.actualStatus,
                "status": row.status,
                "ucl": ucl,
                "lcl": lcl,
                "parameter_type": parameter_type,
                "work_order_number": row.workorder.workOrderNumber,
            }
        )

    # ✅ Already sorted by SQL, but kept for safety
    values.sort(key=lambda x: x["entry_datetime"])

    context = {
        "parameter_name": parameter_name,
        "ucl": ucl,
        "lcl": lcl,
        "mean": mean,
        "values": values,
        "part": part,
        "parameter_type": parameter_type,
        "parameter": parameter,
        "name": "PartWise - ParametersDetail",
    }

    template_name = "Report/InProcess/PartNumberWise/Inprocess - ParametersDetail.html"

    return render(request, template_name, context)
