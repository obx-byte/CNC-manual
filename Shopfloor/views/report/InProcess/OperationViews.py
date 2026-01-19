"""OperationViews module for in-process operation reports."""

from datetime import datetime, timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.template.loader import render_to_string

from ....models.OperationModels import Parameters, ProcessFlow
from ....models.ProjectModels import QmsProject
from ....models.WoModels import WorkOrderNumber


@login_required(login_url="signin")
def ListUniqueProcessFlow(request):
    """List unique process flows for the selected project."""
    slug = request.session.get("selected_project_id")

    if not slug:
        return redirect("ProjectList")

    unique_process = (
        ProcessFlow.objects.filter(part__qmsproject__slug=slug)
        .exclude(fiStatus=True)
        .values("operation_name")
        .annotate(
            part_count=Count("part", distinct=True),
            work_order_count=Count("part__workordernumber"),
        )
    )

    return render(
        request,
        "Report/InProcess/OperationWise/Inprocess - MachineList.html",
        {
            "unique_process": unique_process,
            "name": "list_unique_parameters",
        },
    )


def parse_filter_dates(start_str, end_str):
    """Parse start and end date strings to datetime objects."""
    if not start_str or not end_str:
        return None, None
    try:
        start = datetime.strptime(start_str, "%Y-%m-%d")
        end = (
            datetime.strptime(end_str, "%Y-%m-%d")
            + timedelta(days=1)
            - timedelta(seconds=1)
        )
        return start, end
    except ValueError:
        return None, None


def filter_entries_by_date_and_shift(entries, start_date, end_date, shift):
    """Filter a list of entries by date range and shift."""
    filtered = []
    for entry in entries:
        try:
            entry_datetime_str = f"{entry['date']} {entry['time']}"
            entry_datetime = datetime.strptime(entry_datetime_str, "%Y-%m-%d %I:%M %p")

            if start_date and end_date:
                if not start_date <= entry_datetime <= end_date:
                    continue

            if shift and entry.get("shift") != shift:
                continue

            filtered.append(entry)
        except (KeyError, ValueError):
            # Skip entries with bad/missing date or time format
            continue
    return filtered


@login_required(login_url="signin")
def ShowProcessForParameter(request, processflow):
    """Show process data for a given process flow with filtering."""
    slug = request.session.get("selected_project_id")
    if not slug:
        return redirect("ProjectList")

    try:
        selected_project = QmsProject.objects.get(slug=slug)
    except QmsProject.DoesNotExist:
        return JsonResponse({"error": "Project not found"}, status=404)

    selected_processflow = ProcessFlow.objects.filter(
        operation_name=processflow, part__qmsproject=selected_project
    )

    if not selected_processflow.exists():
        return JsonResponse(
            {"error": "No matching process flow found for the selected project"},
            status=404,
        )

    processflow_name = selected_processflow.first().operation_name
    parameters = Parameters.objects.filter(processflow__in=selected_processflow)
    work_orders = WorkOrderNumber.objects.filter(
        part__qmsproject=selected_project, part__processflow__in=selected_processflow
    )

    part_numbers_dist = work_orders.values_list(
        "part__part_number", flat=True
    ).distinct()

    flattened_data = []

    if request.method == "POST":
        filter_start_date = request.POST.get("start_date")
        filter_end_date = request.POST.get("end_date")
        filter_part_no = request.POST.get("part_no")
        filtered_shift = request.POST.get("shift")

        if filter_part_no:
            work_orders = work_orders.filter(part__part_number=filter_part_no)

        start_date, end_date = parse_filter_dates(filter_start_date, filter_end_date)

        for work_order in work_orders:
            try:
                control_data = work_order.parameterControlData or {}
            except AttributeError:
                # In case parameterControlData is None or missing
                control_data = {}

            operation_data = control_data.get(processflow_name, {})

            for parameter_name, parameter_data in operation_data.items():
                for tear_drop_no, entries in parameter_data.items():
                    # Filter entries based on date and shift
                    filtered_entries = filter_entries_by_date_and_shift(
                        entries, start_date, end_date, filtered_shift
                    )

                    # Get matching parameter object (for LCL, UCL, mean)
                    param = parameters.filter(
                        parameter_name=parameter_name,
                        tear_drop_no=tear_drop_no,
                    ).first()
                    if not param:
                        continue

                    for entry in filtered_entries:
                        flattened_data.append(
                            {
                                "date": entry.get("date", "-"),
                                "time": entry.get("time", "-"),
                                "shift": entry.get("shift", "-"),
                                "employee_code": entry.get("employee_code", "-"),
                                "inspection_id": entry.get("inspection_id", "-"),
                                "frequency": entry.get("frequency", "-"),
                                "machineNumber": entry.get("machineNumber", "-"),
                                "work_order": work_order.workOrderNumber,
                                "part_number": work_order.part.part_number,
                                "parameter_name": parameter_name,
                                "teardrop_no": tear_drop_no,
                                "operation_name": processflow_name,
                                "lcl": param.lcl,
                                "ucl": param.ucl,
                                "mean": param.mean,
                                "actual_val": entry.get("actual_val", "-"),
                                "status": entry.get("status"),
                                "actual_status": entry.get("actualStatus", "-"),
                            }
                        )

        # Sort flattened data by datetime
        flattened_data.sort(
            key=lambda x: datetime.strptime(
                f"{x['date']} {x['time']}", "%Y-%m-%d %I:%M %p"
            )
        )

        # Render filtered data into HTML partial for AJAX
        html = render_to_string(
            "Report/InProcess/OperationWise/FilteredOperation.html",
            {"flattened_data": flattened_data},
        )
        return JsonResponse({"html": html})

    # GET request or no filter: show empty or default data
    return render(
        request,
        "Report/InProcess/OperationWise/Inprocess - MachineDetail.html",
        {
            "flattened_data": flattened_data,
            "part_numbers": part_numbers_dist,
            "parameters": parameters,
            "name": "Operation-Report",
            "csp_nonce": request.csp_nonce,
        },
    )
