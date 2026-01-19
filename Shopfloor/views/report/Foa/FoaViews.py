"""FOA report views for Shopfloor app."""

from collections import defaultdict
from typing import Type

from django.db.models import Model
from django.shortcuts import get_object_or_404, redirect, render

from ....models.FoaModels import (
    Every24hrsData,
    FourMData,
    MajorBreakdownData,
    ProductChangeData,
)
from ....models.OperationModels import Parameters, ProcessFlow

# from Shopfloor.utils.foaMetaData import build_foa_pc_data
from ....models.ProjectModels import PartNo


def get_latest_approved_reports(model: Type[Model], processflow):
    """Get latest approved reports for process flow."""

    report_list = (
        model.objects.filter(processflows=processflow, approval="approved")
        .values("report")
        .order_by("report")
        .distinct()
    )

    latest_entries = []
    for report in report_list:
        latest_entry = (
            model.objects.filter(
                processflows=processflow, report=report["report"], approval="approved"
            )
            .order_by("-date", "-time")
            .first()
        )
        if latest_entry:
            latest_entries.append(latest_entry)

    return latest_entries


# pylint: disable=R0801
def FoaPartList(request):
    """List all parts for FOA reports."""

    slug = request.session.get("selected_project_id")
    if not slug:
        return redirect("ProjectList")
    parts = PartNo.objects.filter(qmsproject__slug=slug)
    return render(
        request,
        "Report/Foa/foaPart.html",
        {
            "parts": parts,
            "name": "foaPart",
        },
    )


def FoaProcess(request, part_id):
    """List all process flows for a part for FOA reports."""

    part = get_object_or_404(PartNo, id=part_id)

    processflows = ProcessFlow.objects.filter(part=part).exclude(fiStatus=True)

    return render(
        request,
        "Report/Foa/foaProcess.html",
        {
            "part": part,
            "processflows": processflows,
            "name": "FoaProcess",
        },
    )


def FoaPcReport(request, processflow_id):
    """List Product Change FOA reports for process flow."""

    processflow = get_object_or_404(ProcessFlow, id=processflow_id)

    report_list = get_latest_approved_reports(ProductChangeData, processflow)

    context = {
        "report_list": report_list,
        "processflow": processflow,
        "name": "foaPcList",
    }

    return render(request, "Report/Foa/PC/foaPC_list.html", context)


# pylint: disable=R0801
def FoaPcReportDetails(request, processflow_id, report_number):
    """Show details of a Product Change FOA report."""

    processflow = get_object_or_404(ProcessFlow, id=processflow_id)

    report_records = ProductChangeData.objects.filter(
        processflows=processflow, report=report_number
    ).order_by("date", "time")

    grouped_data = defaultdict(lambda: {"FOA1": None, "FOA5": None})
    metadata = {}

    for product in report_records:
        key = (product.parameter_name, product.tear_drop_no)

        try:
            parameters = Parameters.objects.get(
                parameter_name=product.parameter_name,
                tear_drop_no=product.tear_drop_no,
                processflow=processflow,
            )
        except Parameters.DoesNotExist:
            parameters = None

        if grouped_data[key]["FOA1"] is None:
            grouped_data[key]["FOA1"] = product.actual_val or product.actualStatus
        else:
            grouped_data[key]["FOA5"] = product.actual_val or product.actualStatus

        grouped_data[key]["parameter_data"] = parameters

    # Get the last product record to fetch date, time, operator, and machine number
    if report_records.exists():
        last_product = report_records.last()
        metadata = {
            "date": last_product.date.strftime("%Y-%m-%d"),
            "time": last_product.time.strftime("%H:%M:%I"),
            "operator": last_product.employee_code,
            "machine_number": last_product.machine_number,
            "approval": last_product.approval,
            "approved_by": last_product.approved_by,
        }

    context = {
        "report_data": list(grouped_data.values()),
        "metadata": metadata,
        "processflow": processflow,
        "name": "foaPcReport",
    }

    return render(request, "Report/Foa/PC/foaPC.html", context)


def Foa24Report(request, processflow_id):
    """List Every 24 Hours FOA reports for process flow."""

    processflow = get_object_or_404(ProcessFlow, id=processflow_id)

    report_list = get_latest_approved_reports(Every24hrsData, processflow)

    context = {
        "report_list": report_list,
        "processflow": processflow,
        "name": "foa24List",
    }

    return render(request, "Report/Foa/24/foa24_list.html", context)


def Foa24ReportDetails(request, processflow_id, report_number):
    """Show details of an Every 24 Hours FOA report."""

    processflow = get_object_or_404(ProcessFlow, id=processflow_id)

    report_records = Every24hrsData.objects.filter(
        processflows=processflow, report=report_number
    ).order_by("date", "time")

    report_data = []
    metadata = {}

    for product in report_records:
        parameter_name = product.parameter_name
        tear_drop_no = product.tear_drop_no

        # Get the corresponding Parameters record
        try:
            parameters = Parameters.objects.get(
                parameter_name=parameter_name,
                tear_drop_no=tear_drop_no,
                processflow=processflow,
            )
        except Parameters.DoesNotExist:
            parameters = None

        # Append data to the report
        report_data.append(
            {
                "product_data": product,
                "parameter_data": parameters,
            }
        )

    if report_records.exists():
        last_product = report_records.last()
        metadata = {
            "date": last_product.date.strftime("%Y-%m-%d"),
            "time": last_product.time.strftime("%I:%M %p"),
            "operator": last_product.employee_code,
            "machine_number": last_product.machine_number,
            "approval": last_product.approval,
            "approved_by": last_product.approved_by,
        }

    context = {
        "report_data": report_data,
        "processflow": processflow,
        "metadata": metadata,
        "name": "foa24Report",
    }

    return render(request, "Report/Foa/24/foa24.html", context)


def FoaMBReport(request, processflow_id):
    """List Major Breakdown FOA reports for process flow."""

    processflow = get_object_or_404(ProcessFlow, id=processflow_id)

    report_list = get_latest_approved_reports(MajorBreakdownData, processflow)

    context = {
        "report_list": report_list,
        "processflow": processflow,
        "name": "foaMbList",
    }

    return render(request, "Report/Foa/MB/foaMB_list.html", context)


def FoaMBReportDetails(request, processflow_id, report_number):
    """Show details of a Major Breakdown FOA report."""

    processflow = get_object_or_404(ProcessFlow, id=processflow_id)

    report_records = MajorBreakdownData.objects.filter(
        processflows=processflow, report=report_number
    ).order_by("date", "time")

    report_data = []
    metadata = {}

    for product in report_records:
        parameter_name = product.parameter_name
        tear_drop_no = product.tear_drop_no

        # Get the corresponding Parameters record
        try:
            parameters = Parameters.objects.get(
                parameter_name=parameter_name,
                tear_drop_no=tear_drop_no,
                processflow=processflow,
            )
        except Parameters.DoesNotExist:
            parameters = None

        # Append data to the report
        report_data.append(
            {
                "product_data": product,
                "parameter_data": parameters,
            }
        )

    if report_records.exists():
        last_product = report_records.last()
        metadata = {
            "date": last_product.date.strftime("%Y-%m-%d"),
            "time": last_product.time.strftime("%I:%M %p"),
            "operator": last_product.employee_code,
            "machine_number": last_product.machine_number,
            "approval": last_product.approval,
            "approved_by": last_product.approved_by,
        }

    context = {
        "report_data": report_data,
        "processflow": processflow,
        "metadata": metadata,
        "name": "foaMbReport",
    }

    return render(request, "Report/Foa/MB/foaMB.html", context)


def Foa4mReport(request, processflow_id):
    """List Four M Change FOA reports for process flow."""

    processflow = get_object_or_404(ProcessFlow, id=processflow_id)

    report_list = get_latest_approved_reports(FourMData, processflow)

    context = {
        "report_list": report_list,
        "processflow": processflow,
        "name": "foa4mList",
    }

    return render(request, "Report/Foa/4M/foa4M_list.html", context)


def Foa4mReportDetails(request, processflow_id, report_number):
    """Show details of a Four M Change FOA report."""

    processflow = get_object_or_404(ProcessFlow, id=processflow_id)

    report_records = FourMData.objects.filter(
        processflows=processflow, report=report_number
    ).order_by("date", "time")

    report_data = []

    for product in report_records:
        parameter_name = product.parameter_name
        tear_drop_no = product.tear_drop_no

        # Get the corresponding Parameters record
        try:
            parameters = Parameters.objects.get(
                parameter_name=parameter_name,
                tear_drop_no=tear_drop_no,
                processflow=processflow,
            )
        except Parameters.DoesNotExist:
            parameters = None

        # Append data to the report
        report_data.append(
            {
                "product_data": product,
                "parameter_data": parameters,
            }
        )

    context = {
        "report_data": report_data,
        "processflow": processflow,
        "name": "foa4mReport",
    }

    return render(request, "Report/Foa/4M/foa4M.html", context)
