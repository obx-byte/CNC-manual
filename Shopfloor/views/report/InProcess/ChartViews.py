# pylint:disable=R0915
"""ChartViews module for in-process control charts and histograms."""

import json
import math
from datetime import datetime, timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from ....models.FiModels import HundredPercentInspection, HundredPercentReport
from ....models.OperationModels import Parameters, ProcessFlow
from ....models.ProjectModels import PartNo
from ....models.WoModels import ParameterControlEntry, WorkOrderNumber


# pylint: disable=R0801
@login_required(login_url="signin")
def ReportForSpc(request):
    """List all parts for the selected project for SPC reports."""

    slug = request.session.get("selected_project_id")

    if not slug:
        return redirect("ProjectList")

    parts = PartNo.objects.filter(qmsproject__slug=slug)
    return render(
        request,
        "Report/InProcess/ControlChartWise/Chart - PartList.html",
        {
            "parts": parts,
            "name": "ReportForSpc",
        },
    )


@login_required(login_url="signin")
def SPC_ProcessFlow_report(request, part_id):
    """List all process flows for a given part for SPC reports."""

    part = get_object_or_404(PartNo, id=part_id)

    processflows = (
        ProcessFlow.objects.filter(part=part)
        .exclude(fiStatus=True)
        .order_by("created_at")
    )

    return render(
        request,
        "Report/InProcess/ControlChartWise/Spc/Spc - OperationList.html",
        {
            "part": part,
            "processflows": processflows,
            "name": "SPC-List",
        },
    )


# pylint: disable=W0613@login_required(login_url="accounts/signin")
def SPC_ProcessFlowChart(request, processflow_id, part_id):
    """Display SPC control chart using ParameterControlEntry instead of JSON."""

    processflow = get_object_or_404(ProcessFlow, id=processflow_id)
    part = processflow.part
    work_orders = WorkOrderNumber.objects.filter(part=part)
    work_order_numbers = [wo.workOrderNumber for wo in work_orders]

    parameter_controls = Parameters.objects.filter(processflow=processflow).exclude(
        inspection_type="Visual"
    )

    # ---------------- DATE FILTER ----------------
    start_str = request.POST.get("start_date")
    end_str = request.POST.get("end_date")

    if start_str and end_str:
        start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_str, "%Y-%m-%d").date()
    else:
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=4)

    # ---------------- BASE QUERY ----------------
    pcd_qs = (
        ParameterControlEntry.objects.filter(
            processflow=processflow,
            workorder__part=part,
            date__gte=start_date,
            date__lte=end_date,
        )
        .exclude(actualVal__isnull=True)
        .order_by("date", "time")
    )

    # ---------------- BUILD DATA MAP ----------------
    parameter_data_map = {
        f"{pc.parameter_name}_{pc.tear_drop_no}": {
            "parameter_name": pc.parameter_name,
            "teardrop_no": pc.tear_drop_no,
            "ucl": pc.ucl,
            "lcl": pc.lcl,
            "mean": pc.mean,
            "data_points": [],
        }
        for pc in parameter_controls
    }

    # ---------------- COLLECT ALL VALUES ----------------
    for entry in pcd_qs.values(
        "parameter__parameter_name",
        "parameter__tear_drop_no",
        "frequency",
        "actualVal",
        "date",
        "time",
    ).order_by("date", "time"):

        param_name = entry["parameter__parameter_name"]
        td_no = entry["parameter__tear_drop_no"]
        freq = entry["frequency"]
        val = entry["actualVal"]

        if not (param_name and td_no and freq and val):
            continue

        key = f"{param_name}_{td_no}"

        # ✅ SAFETY CHECK (THIS PREVENTS KEYERROR)
        if key not in parameter_data_map:
            # Skip entries that are not in Parameters master
            continue

        parameter_data_map[key]["data_points"].append(
            {
                "frequency": int(freq),
                "value": float(val),
                "datetime": f"{entry['date']} {entry['time']}",
            }
        )

    # ---------------- FORMAT FOR TEMPLATE ----------------
    chart_data = []

    for data in parameter_data_map.values():

        # If no readings → push dummy point so UCL/LCL lines always show
        if not data["data_points"]:
            data["data_points"].append(
                {"frequency": 0, "value": data["mean"], "datetime": "No Data"}
            )

        chart_data.append(
            {
                "parameter_name": data["parameter_name"],
                "teardrop_no": data["teardrop_no"],
                "ucl": data["ucl"],
                "lcl": data["lcl"],
                "mean": data["mean"],
                "frequencies": [d["frequency"] for d in data["data_points"]],
                "actual_values": [d["value"] for d in data["data_points"]],
                "datetimes": [d["datetime"] for d in data["data_points"]],
            }
        )

    # Debug print
    print(chart_data)

    # ---------------- RENDER ----------------
    return render(
        request,
        "Report/InProcess/ControlChartWise/Spc/Spc- NormalChart.html",
        {
            "processflow": processflow,
            "parameter_controls": parameter_controls,
            "chart_data": chart_data,
            "work_order_numbers": work_order_numbers,
            "name": "SPC-Report",
            "start_date": start_date,
            "end_date": end_date,
        },
    )


def SafetyParameters(request, part_id):
    """Show processflows which have safety (critical) parameters"""

    part = get_object_or_404(PartNo, id=part_id)

    # ✅ Only processflows that actually have safety parameters
    processflows = (
        ProcessFlow.objects.filter(
            part=part, qc=True, ParameterProcess__critical_parameter=True
        )
        .exclude(fiStatus=True)
        .distinct()
    )

    # ✅ Only safety parameters under those processflows
    parameters = Parameters.objects.filter(
        processflow__in=processflows, critical_parameter=True
    ).select_related("processflow")

    return render(
        request,
        "Report/InProcess/ControlChartWise/Histogram/Histo - SafetyProcess.html",
        {
            "part": part,
            "processflows": processflows,  # only valid safety PFs
            "parameters": parameters,  # only safety parameters
            "name": "SafetyParam",
        },
    )


def calculate_histogram_ranges(actual_values, LSL, USL, class_interval_value):
    """Calculate histogram bins for the given actual values and limits."""
    bins = []
    current_lsl = LSL

    while current_lsl < USL:
        next_bin = round(current_lsl + class_interval_value, 3)
        next_bin = min(next_bin, USL)

        count = sum(1 for val in actual_values if current_lsl <= val < next_bin)

        bins.append(
            {
                "range": f"{current_lsl:.3f} - {next_bin:.3f}",
                "count": count,
                "x": current_lsl,
                "x2": next_bin,
            }
        )

        current_lsl = next_bin

    return bins


@login_required(login_url="accounts/signin")
def HistoParam(request, parameter_id):

    parameter = get_object_or_404(Parameters, id=parameter_id)
    part = parameter.processflow.part

    processSFiStatus = parameter.processflow.fiStatus
    work_orders = WorkOrderNumber.objects.filter(part=part)

    today = datetime.today().date()
    default_start = today - timedelta(days=7)
    default_end = today

    start_str = request.POST.get("start_date")
    end_str = request.POST.get("end_date")

    start_date = (
        datetime.strptime(start_str, "%Y-%m-%d").date() if start_str else default_start
    )

    end_date = datetime.strptime(end_str, "%Y-%m-%d").date() if end_str else default_end

    USL = parameter.ucl
    LSL = parameter.lcl

    actual_values = []

    if not processSFiStatus:
        pcd_qs = ParameterControlEntry.objects.filter(
            workorder__part=part,
            processflow=parameter.processflow,
            parameter=parameter,
        ).exclude(actualVal__isnull=True)

        if start_date and end_date:
            pcd_qs = pcd_qs.filter(date__gte=start_date, date__lte=end_date)

        actual_values = [
            float(entry["actualVal"])
            for entry in pcd_qs.values("actualVal").order_by("frequency")
        ]
    else:
        inspections = HundredPercentInspection.objects.filter(workorder__in=work_orders)
        reports = HundredPercentReport.objects.filter(
            inspection__in=inspections, parameter_name=parameter.parameter_name
        )

        for report in reports:
            try:
                actual_values.append(float(report.actual_val))
            except (ValueError, TypeError):
                continue

        USL = (
            parameter.ucl
            if parameter.ucl
            else (max(actual_values) if actual_values else 10)
        )
        LSL = (
            parameter.lcl
            if parameter.lcl
            else (min(actual_values) if actual_values else 0)
        )
        actual_values = [v for v in actual_values if LSL <= v <= USL]

    if not actual_values:
        return render(
            request,
            "Report/InProcess/ControlChartWise/Histogram/histogram.html",
            {
                "results": [],
                "no_data": True,
                "start_date": start_date,
                "end_date": end_date,
            },
        )

    SumOfActualInput = sum(actual_values)
    CountOfActualInput = len(actual_values)
    AverageXBar = SumOfActualInput / CountOfActualInput
    MaxOfActualInput = max(actual_values)
    MinOfActualInput = min(actual_values)
    RangeRBar = MaxOfActualInput - MinOfActualInput
    StandardDeviation = RangeRBar / 2.326

    if StandardDeviation == 0:
        CP = CPK = 0
        std_dev_zero = True
    else:
        CP = round((USL - LSL) / (6 * StandardDeviation), 3)
        UslMain = (USL - AverageXBar) / (3 * StandardDeviation)
        LslMain = (AverageXBar - LSL) / (3 * StandardDeviation)
        CPK = round(min(UslMain, LslMain), 3)
        std_dev_zero = False

    ClassInterval = math.sqrt(CountOfActualInput)
    ClassIntervalQty = max(1, math.ceil(ClassInterval))
    ClassIntervalValue = round((USL - LSL) / ClassIntervalQty, 3)

    histogram_bins = calculate_histogram_ranges(
        actual_values, LSL, USL, ClassIntervalValue
    )

    highcharts_data = [
        {"x": float(bin["x"]), "x2": float(bin["x2"]), "y": bin["count"]}
        for bin in histogram_bins
    ]

    results = [
        {
            "parameter_name": parameter.parameter_name,  # ✅ ONLY string
            "parameter_id": parameter.id,
            "USL": USL,
            "LSL": LSL,
            "highcharts_data": highcharts_data,
            "CP": CP,
            "CPK": CPK,
            "ClassIntervalValue": ClassIntervalValue,
            "std_dev_zero": std_dev_zero,
        }
    ]

    return render(
        request,
        "Report/InProcess/ControlChartWise/Histogram/histogram.html",
        {
            "results": results,
            "start_date": start_date,
            "end_date": end_date,
        },
    )
