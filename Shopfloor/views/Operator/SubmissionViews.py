# pylint: disable=R1705
"""Operator submission views for parameter and FOA updates."""

import json
import traceback

from django.db import IntegrityError, transaction
from django.db.models import Max
from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from Shopfloor.functions.FoaService import (
    add24Data,
    addFourMchangeData,
    addMajorBreakdownData,
    addProductChangeData,
)
from Shopfloor.functions.pdrService import addPdrData

from ...models.OperationModels import Parameters
from ...models.WoModels import ParameterControlEntry, WorkOrderNumber
from ...utils.createLog import CreateLog


def handle_foa_process(work_order, parameter, param, request):
    """Handle foa Process"""
    foaValue = param.get("foaValue")
    common_args = {
        "workOrder_ins": work_order,
        "parameter_id": parameter.id,
        "process_id": parameter.processflow.id,
        "tear_drop_no": parameter.tear_drop_no,
        "status": param.get("status", "not_ok") or None,
        "actualVal": param.get("actual_val"),
        "actualStatus": param.get("actualStatus"),
        "employee_code": param.get("employee_code"),
        "InspectionType": param.get("InspectionType"),
        "machineNumber": param.get("machineNumber"),
        "request": request,
    }

    if foaValue == "forEvery24hrs":
        add24Data(**common_args)
    elif foaValue == "productChange":
        addProductChangeData(**common_args)
    elif foaValue == "majorBreakdown":
        addMajorBreakdownData(**common_args)
    elif foaValue == "fourMchange":
        addFourMchangeData(**common_args)


def update_actual_values(request, work_order_id):
    """Update actual values and FOA data for work order."""
    if request.method == "POST":
        work_order = get_object_or_404(WorkOrderNumber, id=work_order_id)
        workorder_number = work_order.workOrderNumber
        parameters_data = json.loads(request.POST.get("parameters_data"))

        for param in parameters_data:
            parameter = Parameters.objects.get(id=param["parameter_id"])

            method_of_inspection = parameter.method_of_inspection
            tear_drop_no = parameter.tear_drop_no

            actual_status = param.get("actualStatus")
            status = param.get("status", "not_ok")
            actual_val = param.get("actual_val")
            employee_code = param.get("employee_code")
            frequency = param.get("frequency")
            abnormal_situation = param.get("buttonType")
            InspectionType = param.get("InspectionType")
            machineNumber = param.get("machineNumber")

            final_status = status if status else None

            if InspectionType != "Foa Process":
                work_order.addPCD(
                    parameter=parameter.parameter_name,
                    operation_name=parameter.processflow.operation_name,
                    method_of_inspection=method_of_inspection,
                    tear_drop_no=tear_drop_no,
                    status=final_status,
                    actualVal=actual_val,
                    actualStatus=actual_status,
                    employee_code=employee_code,
                    frequency=frequency,
                    abnormal_situation=abnormal_situation,
                    InspectionType=InspectionType,
                    machineNumber=machineNumber,
                    request=request,
                )

            else:

                handle_foa_process(work_order, parameter, param, request)

        CreateLog(
            request,
            0,
            (
                f"Values Updated for  WorkOrder Number {workorder_number} "
                f"and Parameter Name {parameter.parameter_name}"
            ),
        )

        work_order.save()

        return JsonResponse(
            {"success": True, "message": "Parameter values updated successfully."}
        )
    else:
        return JsonResponse({"success": False, "message": "Invalid request method"})


def FiUpdateActualValues(request, work_order_id):
    """Update actual values for final inspection."""
    if request.method == "POST":
        work_order = get_object_or_404(WorkOrderNumber, id=work_order_id)
        workorder_number = work_order.workOrderNumber
        parameters_data = json.loads(request.POST.get("parameters_data"))
        part = work_order.part

        for param in parameters_data:
            parameter = Parameters.objects.get(id=param["parameter_id"])

            actual_status = param.get("actualStatus")
            status = param.get("status", "not_ok")
            actual_val = param.get("actual_val")
            employee_code = param.get("employee_code")

            final_status = status if status else None

            addPdrData(
                workOrder_ins=work_order,
                parameter_id=parameter.id,
                part=part,
                status=final_status,
                actualVal=actual_val,
                actualStatus=actual_status,
                employee_code=employee_code,
                InspectionType="Final Inspection",
                request=request,
            )

        CreateLog(
            request,
            0,
            (
                f"Values Updated for  WorkOrder Number {workorder_number} "
                f"and Parameter Name {parameter.parameter_name}"
            ),
        )

        work_order.save()

        return JsonResponse(
            {"success": True, "message": "Parameter values updated successfully."}
        )
    else:
        return JsonResponse({"success": False, "message": "Invalid request method"})
