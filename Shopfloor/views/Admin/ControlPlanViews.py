"""ControlPlanViews module for managing control plans in admin interface."""

import json
import traceback

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from Accounts.models import Employee

from ...models.OperationModels import Parameters, ProbesParameters, ProcessFlow
from ...models.ProjectModels import PartNo, SapPlant
from ...models.WoModels import WorkOrderNumber
from ...utils.createLog import CreateLog


def _create_process_flow_and_parameters(partno_instance, combined_parameters):
    """Create ProcessFlow and related Parameters for a part number instance."""
    for operation in combined_parameters:
        main = operation.get("machineNumbers", "")

        new_operation_nos = json.loads(main) if main else []
        operation_numbers = [item["value"] for item in new_operation_nos]
        final_operation_numbers = [
            num.strip() for num in operation_numbers if num.strip()
        ]

        process_flow = ProcessFlow.objects.create(
            part=partno_instance,
            operation_name=operation["operationName"].upper().strip(),
            drawing_part_no=operation["drawingNumber"].upper().strip(),
            description=operation["description"].upper().strip(),
            machine_numbers=final_operation_numbers,
            qc=operation["qcChecked"],
        )

        for param in operation.get("parameters", []):
            frequency_criteria = param.get("frequencies")
            critical_parameter = param.get("CriticalParameter") == "on"
            critical_parameter_type = param.get("criticalParameterType")

            Parameters.objects.create(
                tear_drop_no=param["tearDropNo"],
                processflow=process_flow,
                parameter_name=param["parameterName"].capitalize(),
                inspection_type=param["inspectionType"],
                method_of_inspection=param["methodOfInspection"],
                ucl=param["ucl"],
                lcl=param["lcl"],
                mean=param["mean"],
                frequency_criteria=frequency_criteria,
                manualStatus=param["manualStatus"],
                critical_parameter=critical_parameter,
                critical_parameter_type=critical_parameter_type,
            )


# pylint: disable=R0801
@transaction.atomic
@login_required(login_url="signin")
def UpdateControlPlan(request, part_id):
    """Update the control plan for a given part number."""

    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id not in ["4", "5", "6"]:
        CreateLog(request, 1, "Unauthorized Role")
        logout(request)
        return redirect("signin")

    part = get_object_or_404(PartNo, id=part_id)

    if request.method == "POST":
        try:
            partno_id = request.POST.get("partno_id")
            control_plan_rev_no = request.POST.get("controlPlanRevNo")
            existing_parameters = json.loads(
                request.POST.get("existingParameters", "[]")
            )
            current_parameters = json.loads(request.POST.get("currentParameters", "[]"))
            combined_parameters = existing_parameters + current_parameters

            if not partno_id:
                return JsonResponse({"error": "Missing required fields"}, status=400)

            part = PartNo.objects.get(id=partno_id)

            partno_instance = PartNo.objects.create(
                qmsproject=part.qmsproject,
                part_number=part.part_number,
                part_desc=part.part_desc,
                sapMaterialCode=part.sapMaterialCode,
                control_plan_no=part.control_plan_no,
                control_plan_rev_no=control_plan_rev_no,
                production_order_qty=0,
            )

            WorkOrderNumber.objects.filter(
                Q(part=partno_id)
                & (
                    Q(finalInspectionData__isnull=True)
                    | Q(parameterControlData__isnull=True)
                )
            ).update(part=partno_instance)

            _create_process_flow_and_parameters(partno_instance, combined_parameters)

            CreateLog(
                request,
                0,
                (
                    "Control plan updated successfully for"
                    f" the Part Number {partno_instance.part_number}"
                ),
            )

            return JsonResponse(
                {
                    "success": True,
                    "message": "Control plan changed successfully",
                    "redirect_url": f"/workorder/{partno_instance.id}/",
                }
            )

        except:

            CreateLog(
                request,
                2,
                (
                    f"Unexpected error while updating the control plan"
                    f" for Part Number {part.part_number}: {traceback.format_exc()}"
                ),
            )
            return JsonResponse({"error": "Something went wrong"}, status=500)

    processflows = ProcessFlow.objects.filter(part=part)
    parameters_data = []

    for processflow in processflows:
        param_controls = Parameters.objects.filter(processflow=processflow)
        probes = ProbesParameters.objects.filter(parameter__processflow=processflow)

        # map parameter.id -> first probe
        first_probes = {}
        for p in param_controls:
            first_probes[p.id] = ProbesParameters.objects.filter(parameter=p).first()

        parameters_data.append(
            {
                "processflow": processflow,
                "parameters_controls": param_controls,
                "probes": probes,
                "first_probes": first_probes,
            }
        )

    for item in parameters_data:
        pass
    return render(
        request,
        "Admin/controlplan.html",
        {
            "partnos": part,
            "plants": SapPlant.objects.all(),
            "parameters_data": parameters_data,
            "name": "UpdateControlPlan",
        },
    )
