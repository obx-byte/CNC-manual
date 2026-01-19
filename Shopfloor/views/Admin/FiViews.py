"""FiViews module for admin views handling FI process submissions."""

import json

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from Accounts.models import Employee

from ...models.OperationModels import Parameters, ProcessFlow
from ...models.ProjectModels import PartNo
from ...utils.createLog import CreateLog


# pylint: disable=R0801
@login_required(login_url="signin")
def FiProcessSubmission(request, part_id):
    """Render the FI process submission page for a part number."""

    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id in ["4", "5", "6"]:
        part = PartNo.objects.get(id=part_id)

        processflows = ProcessFlow.objects.filter(part=part.id, fiStatus=True)
        parameters_data = [
            {
                "processflow": processflow,
                "parameters_controls": Parameters.objects.filter(
                    processflow=processflow
                ),
            }
            for processflow in processflows
        ]

        return render(
            request,
            "Admin/fiflow.html",
            {
                "partnos": part,
                "parameters_data": parameters_data,
                "name": "FiProcessSubmission",
            },
        )

    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def add_process(request):
    """Add a new process and its parameters for a part number."""

    if request.method == "POST":
        partno_id = request.POST.get("partno_id")

        part = get_object_or_404(PartNo, id=partno_id)

        operation_name = request.POST.get("process")
        drawing_part_no = request.POST.get("component_number")
        qc = request.POST.get("qc") == "true"
        parameters_data = json.loads(request.POST.get("parameters", "[]"))

        try:
            part = PartNo.objects.get(id=partno_id)
            partno = part.part_number

            process_flow = ProcessFlow.objects.create(
                part=part,
                drawing_part_no=drawing_part_no,
                fiStatus=True,
                operation_name=operation_name.upper().strip(),
                qc=qc,
            )

            for param in parameters_data:

                critical_parameter = param.get("critical_parameter")

                critical_parameter = (
                    critical_parameter == "on" if critical_parameter else False
                )

                Parameters.objects.create(
                    processflow=process_flow,
                    tear_drop_no=param.get("TeardropNo"),
                    parameter_name=param.get("parameterName"),
                    inspection_type=param.get("inspectionType"),
                    method_of_inspection=param.get("MethodOfInspection"),
                    ucl=param.get("ucl"),
                    lcl=param.get("lcl"),
                    mean=param.get("mean"),
                    manualStatus=param.get("manualStatus"),
                    critical_parameter=critical_parameter,
                    critical_parameter_type=param.get("critical_parameter_type"),
                )

            CreateLog(
                request,
                0,
                f"Process Created for Part Number -- {partno}",
            )

            return JsonResponse(
                {"success": True, "message": "Process created successfully"}
            )

        except PartNo.DoesNotExist:
            return JsonResponse({"success": False, "error": "PartNo not found"})

        except (KeyError, ValueError, TypeError) as e:
            return JsonResponse({"success": False, "error": str(e)})

    return JsonResponse({"success": False, "error": "Invalid request method"})
