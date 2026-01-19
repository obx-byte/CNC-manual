"""FoaViews for handling First-Off Approval (FOA) inspection approval workflows."""

import json
import traceback
from collections import defaultdict
from typing import Any, Dict, List, Type

from django.contrib.auth import logout
from django.db.models import Model
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from Accounts.models import Employee
from Shopfloor.utils.createLog import CreateLog

from ...models.FoaModels import (
    Every24hrsData,
    FourMData,
    MajorBreakdownData,
    ProductChangeData,
)
from ...models.OperationModels import Parameters, ProcessFlow
from ...models.ProjectModels import PartNo


def get_report_list_with_latest_entry(
    model: Type[Model], processflow
) -> List[Dict[str, Any]]:
    """Get a list of reports for a process flow with latest entry info."""
    report_list = (
        model.objects.filter(processflows=processflow)
        .values("report")
        .order_by("report")
        .distinct()
    )

    for report in report_list:
        latest_entry = (
            model.objects.filter(processflows=processflow, report=report["report"])
            .order_by("-date", "-time")
            .first()
        )

        report["date"] = latest_entry.date if latest_entry else None
        report["approval"] = latest_entry.approval if latest_entry else None

    return list(report_list)


# pylint: disable=R0801
def FoaApprovalProcess(request, part_id):
    """Render the FOA approval process page for a given part."""
    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id in ["2", "3", "4", "5", "6"]:

        part = get_object_or_404(PartNo, id=part_id)

        processflows = ProcessFlow.objects.filter(part=part).exclude(fiStatus=True)

        return render(
            request,
            "Inspection/Foa/operationListFoa.html",
            {
                "part": part,
                "processflows": processflows,
            },
        )

    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def FoaPcApproval(request, processflow_id):
    """Render the Product Change approval page for a process flow."""
    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id in ["2", "3", "4", "5", "6"]:
        processflow = get_object_or_404(ProcessFlow, id=processflow_id)

        report_list = get_report_list_with_latest_entry(ProductChangeData, processflow)

        context = {
            "report_list": report_list,
            "processflow": processflow,
            "csp_nonce": request.csp_nonce,
        }
        return render(request, "Inspection/Foa/foaPcApproval.html", context)

    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


# pylint: disable=R0801
def FoaPcJSon(request, processflow_id, report_number):
    """Return JSON data for a specific product change report."""
    processflow = get_object_or_404(ProcessFlow, id=processflow_id)
    report_records = ProductChangeData.objects.filter(
        processflows=processflow, report=report_number
    ).order_by("date", "time")

    grouped_data = defaultdict(
        lambda: {"FOA1": None, "FOA5": None, "parameter_data": {}}
    )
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

        if not grouped_data[key]["parameter_data"]:  # Prevent overwriting
            grouped_data[key]["parameter_data"] = {
                "tear_drop_no": parameters.tear_drop_no if parameters else "",
                "parameter_name": parameters.parameter_name if parameters else "",
                "ucl": parameters.ucl if parameters else "",
                "lcl": parameters.lcl if parameters else "",
                "method_of_inspection": (
                    parameters.method_of_inspection if parameters else ""
                ),
                "critical_parameter_type": (
                    parameters.critical_parameter_type if parameters else ""
                ),
            }

    if report_records.exists():
        last_product = report_records.last()

        metadata = {
            "date": last_product.date.strftime("%Y-%m-%d"),
            "time": last_product.time.strftime("%I:%M %p"),
            "operator": last_product.employee_code,
            "machine_number": last_product.machine_number,
        }

    data = {
        "processflow": {
            "part_name": processflow.part.part_desc,
            "part_number": processflow.part.part_number,
            "control_plan_no": processflow.part.control_plan_no,
            "operation_name": processflow.operation_name,
        },
        "report_data": list(grouped_data.values()),  # Append only unique values
        "report_number": report_number,
        "processflow_id": str(processflow.id),
        "metadata": metadata,
    }

    return JsonResponse(data)


def FoaPcApproveJson(request):
    """Approve or reject a product change report."""
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            approver_name = data.get("approver_name")
            processflow_id = data.get("processflow_id")
            report_number = data.get("report_number")
            status = data.get("status")

            updated_records = 0
            if status is not None and approver_name is not None:
                updated_records = ProductChangeData.objects.filter(
                    processflows_id=processflow_id, report=report_number
                ).update(approval=status, approved_by=approver_name)

            if updated_records > 0:
                return JsonResponse(
                    {"success": True, "message": f"Report {status} successfully!"}
                )
            return JsonResponse(
                {"success": False, "message": "No records updated."}, status=404
            )
        except json.JSONDecodeError:
            return JsonResponse(
                {"success": False, "message": "Invalid JSON data."}, status=400
            )
        except:
            CreateLog(request, 2, traceback.format_exc())

            return JsonResponse(
                {"success": False, "message": "Something Went Wrong"}, status=500
            )

    return JsonResponse(
        {"success": False, "message": "Invalid request method."}, status=405
    )


# --------------------------- xxxxxxxx------------------------


def Foa24Approval(request, processflow_id):
    """Render the 24-hour approval page for a process flow."""
    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id in ["2", "3", "4", "5", "6"]:
        processflow = get_object_or_404(ProcessFlow, id=processflow_id)

        report_list = get_report_list_with_latest_entry(Every24hrsData, processflow)

        context = {
            "report_list": report_list,
            "processflow": processflow,
            "csp_nonce": request.csp_nonce,
        }
        return render(request, "Inspection/Foa/foa24Approval.html", context)

    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def Foa24JSon(request, processflow_id, report_number):
    """Return JSON data for a specific 24-hour report."""
    processflow = get_object_or_404(ProcessFlow, id=processflow_id)
    report_records = Every24hrsData.objects.filter(
        processflows=processflow, report=report_number
    ).order_by("date", "time")

    report_data = []

    for product in report_records:
        try:
            parameters = Parameters.objects.get(
                parameter_name=product.parameter_name,
                tear_drop_no=product.tear_drop_no,
                processflow=processflow,
            )
        except Parameters.DoesNotExist:
            parameters = None

        report_data.append(
            {
                "product_data": {
                    "date": product.date.strftime("%Y-%m-%d"),
                    "time": product.time.strftime("%I:%M %p"),
                    "employee_code": product.employee_code,
                    "machine_number": product.machine_number,
                    "actual_val": product.actual_val,
                    "actualStatus": product.actualStatus,
                },
                "parameter_data": {
                    "tear_drop_no": parameters.tear_drop_no if parameters else "",
                    "parameter_name": parameters.parameter_name if parameters else "",
                    "ucl": parameters.ucl if parameters else "",
                    "lcl": parameters.lcl if parameters else "",
                    "method_of_inspection": (
                        parameters.method_of_inspection if parameters else ""
                    ),
                    "critical_parameter_type": (
                        parameters.critical_parameter_type if parameters else ""
                    ),
                },
                "FOA1": (product.actual_val) or (product.actualStatus),
            }
        )

    data = {
        "processflow": {
            "part_name": processflow.part.part_desc,
            "part_number": processflow.part.part_number,
            "control_plan_no": processflow.part.control_plan_no,
            "operation_name": processflow.operation_name,
        },
        "report_data": report_data,
        "report_number": report_number,
        "processflow_id": str(processflow.id),
        "metadata": {
            "date": (
                report_records[0].date.strftime("%Y-%m-%d") if report_records else ""
            ),
            "time": (
                report_records[0].time.strftime("%I:%M %p") if report_records else ""
            ),
            "operator": report_records[0].employee_code if report_records else "",
            "machine_number": (
                report_records[0].machine_number if report_records else ""
            ),
        },
    }

    return JsonResponse(data)


def Foa24ApproveJson(request):
    """Approve or reject a 24-hour report."""
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            approver_name = data.get("approver_name")
            processflow_id = data.get("processflow_id")
            report_number = data.get("report_number")
            status = data.get("status")

            updated_records = 0
            if status is not None and approver_name is not None:
                updated_records = Every24hrsData.objects.filter(
                    processflows_id=processflow_id, report=report_number
                ).update(approval=status, approved_by=approver_name)

            if updated_records > 0:
                return JsonResponse(
                    {"success": True, "message": f"Report {status} successfully!"}
                )
            return JsonResponse(
                {"success": False, "message": "No records updated."}, status=404
            )
        except json.JSONDecodeError:
            return JsonResponse(
                {"success": False, "message": "Invalid JSON data."}, status=400
            )
        except:
            CreateLog(request, 2, traceback.format_exc())

            return JsonResponse(
                {"success": False, "message": "Something Went Wrong"}, status=500
            )

    return JsonResponse(
        {"success": False, "message": "Invalid request method."}, status=405
    )


# --------------- xxxxxxxx ---------------------


def FoaMbApproval(request, processflow_id):
    """Render the Major Breakdown approval page for a process flow."""
    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id in ["2", "3", "4", "5", "6"]:
        processflow = get_object_or_404(ProcessFlow, id=processflow_id)

        report_list = get_report_list_with_latest_entry(MajorBreakdownData, processflow)

        context = {
            "report_list": report_list,
            "processflow": processflow,
            "csp_nonce": request.csp_nonce,
        }
        return render(request, "Inspection/Foa/foaMbApproval.html", context)

    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def FoaMbJson(request, processflow_id, report_number):
    """Return JSON data for a specific major breakdown report."""
    processflow = get_object_or_404(ProcessFlow, id=processflow_id)
    report_records = MajorBreakdownData.objects.filter(
        processflows=processflow, report=report_number
    ).order_by("date", "time")

    report_data = []

    for product in report_records:
        try:
            parameters = Parameters.objects.get(
                parameter_name=product.parameter_name,
                tear_drop_no=product.tear_drop_no,
                processflow=processflow,
            )
        except Parameters.DoesNotExist:
            parameters = None

        report_data.append(
            {
                "product_data": {
                    "date": product.date.strftime("%Y-%m-%d"),
                    "time": product.time.strftime("%I:%M %p"),
                    "employee_code": product.employee_code,
                    "machine_number": product.machine_number,
                    "actual_val": product.actual_val,
                    "actualStatus": product.actualStatus,
                },
                "parameter_data": {
                    "tear_drop_no": parameters.tear_drop_no if parameters else "",
                    "parameter_name": parameters.parameter_name if parameters else "",
                    "ucl": parameters.ucl if parameters else "",
                    "lcl": parameters.lcl if parameters else "",
                    "method_of_inspection": (
                        parameters.method_of_inspection if parameters else ""
                    ),
                    "critical_parameter_type": (
                        parameters.critical_parameter_type if parameters else ""
                    ),
                },
                "FOA1": (product.actual_val) or (product.actualStatus),
            }
        )

    data = {
        "processflow": {
            "part_name": processflow.part.part_desc,
            "part_number": processflow.part.part_number,
            "control_plan_no": processflow.part.control_plan_no,
            "operation_name": processflow.operation_name,
        },
        "report_data": report_data,
        "report_number": report_number,
        "processflow_id": str(processflow.id),
        "metadata": {
            "date": (
                report_records[0].date.strftime("%Y-%m-%d") if report_records else ""
            ),
            "time": (
                report_records[0].time.strftime("%I:%M %p") if report_records else ""
            ),
            "operator": report_records[0].employee_code if report_records else "",
            "machine_number": (
                report_records[0].machine_number if report_records else ""
            ),
        },
    }

    return JsonResponse(data)


def FoaMbApproveJson(request):
    """Approve or reject a major breakdown report."""
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            approver_name = data.get("approver_name")
            processflow_id = data.get("processflow_id")
            report_number = data.get("report_number")
            status = data.get("status")

            updated_records = 0
            if status is not None and approver_name is not None:
                updated_records = MajorBreakdownData.objects.filter(
                    processflows_id=processflow_id, report=report_number
                ).update(approval=status, approved_by=approver_name)

            if updated_records > 0:
                return JsonResponse(
                    {"success": True, "message": f"Report {status} successfully!"}
                )
            return JsonResponse(
                {"success": False, "message": "No records updated."}, status=404
            )
        except json.JSONDecodeError:
            return JsonResponse(
                {"success": False, "message": "Invalid JSON data."}, status=400
            )
        except:
            CreateLog(request, 2, traceback.format_exc())

            return JsonResponse(
                {"success": False, "message": "Something Went Wrong"}, status=500
            )

    return JsonResponse(
        {"success": False, "message": "Invalid request method."}, status=405
    )


# ------------------------- xxxxxxxx -----------------------


def Foa4mApproval(request, processflow_id):
    """Render the FourM Change approval page for a process flow."""
    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id in ["2", "3", "4", "5", "6"]:
        processflow = get_object_or_404(ProcessFlow, id=processflow_id)

        report_list = get_report_list_with_latest_entry(FourMData, processflow)

        context = {
            "report_list": report_list,
            "processflow": processflow,
            "csp_nonce": request.csp_nonce,
        }
        return render(request, "Inspection/Foa/foaPcApproval.html", context)

    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def Foa4mJson(request, processflow_id, report_number):
    """Return JSON data for a specific FourM change report."""
    processflow = get_object_or_404(ProcessFlow, id=processflow_id)
    report_records = FourMData.objects.filter(
        processflows=processflow, report=report_number
    ).order_by("date", "time")

    report_data = []

    for product in report_records:
        try:
            parameters = Parameters.objects.get(
                parameter_name=product.parameter_name,
                tear_drop_no=product.tear_drop_no,
                processflow=processflow,
            )
        except Parameters.DoesNotExist:
            parameters = None

        report_data.append(
            {
                "product_data": {
                    "date": product.date.strftime("%Y-%m-%d"),
                    "time": product.time.strftime("%I:%M %p"),
                    "employee_code": product.employee_code,
                    "machine_number": product.machine_number,
                    "actual_val": product.actual_val,
                    "actualStatus": product.actualStatus,
                },
                "parameter_data": {
                    "tear_drop_no": parameters.tear_drop_no if parameters else "",
                    "parameter_name": parameters.parameter_name if parameters else "",
                    "ucl": parameters.ucl if parameters else "",
                    "lcl": parameters.lcl if parameters else "",
                    "method_of_inspection": (
                        parameters.method_of_inspection if parameters else ""
                    ),
                    "critical_parameter_type": (
                        parameters.critical_parameter_type if parameters else ""
                    ),
                },
                "FOA1": (product.actual_val) or (product.actualStatus),
            }
        )

    data = {
        "processflow": {
            "part_name": processflow.part.part_desc,
            "part_number": processflow.part.part_number,
            "control_plan_no": processflow.part.control_plan_no,
            "operation_name": processflow.operation_name,
        },
        "report_data": report_data,
        "report_number": report_number,
        "processflow_id": str(processflow.id),
        "metadata": {
            "date": (
                report_records[0].date.strftime("%Y-%m-%d") if report_records else ""
            ),
            "time": (
                report_records[0].time.strftime("%I:%M %p") if report_records else ""
            ),
            "operator": report_records[0].employee_code if report_records else "",
            "machine_number": (
                report_records[0].machine_number if report_records else ""
            ),
        },
    }

    return JsonResponse(data)


def Foa4mApproveJson(request):
    """Approve or reject a FourM change report."""
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            approver_name = data.get("approver_name")
            processflow_id = data.get("processflow_id")
            report_number = data.get("report_number")
            status = data.get("status")

            updated_records = 0
            if status is not None and approver_name is not None:
                updated_records = FourMData.objects.filter(
                    processflows_id=processflow_id, report=report_number
                ).update(approval=status, approved_by=approver_name)

            if updated_records > 0:
                return JsonResponse(
                    {"success": True, "message": f"Report {status} successfully!"}
                )
            return JsonResponse(
                {"success": False, "message": "No records updated."}, status=404
            )
        except json.JSONDecodeError:
            return JsonResponse(
                {"success": False, "message": "Invalid JSON data."}, status=400
            )
        except:
            CreateLog(request, 2, traceback.format_exc())

            return JsonResponse(
                {"success": False, "message": "Something Went Wrong"}, status=500
            )

    return JsonResponse(
        {"success": False, "message": "Invalid request method."}, status=405
    )
