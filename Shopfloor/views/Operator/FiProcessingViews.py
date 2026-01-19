# pylint: disable=W0120
"""Shopfloor Operator FI and 100% inspection views."""

import json
import traceback
from datetime import datetime

from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from ...models.FiModels import HundredPercentInspection, HundredPercentReport
from ...models.OperationModels import Parameters, ProcessFlow
from ...models.WoModels import WorkOrderNumber
from ...utils.createLog import CreateLog


# pylint: disable=R0801
@csrf_exempt
def FiProcessAssemble(request):
    """Assemble FI process parameters."""
    if request.method == "POST":
        process_qr_value = request.POST.get("BtnValue")
        print(process_qr_value)

        try:
            process_flows = ProcessFlow.objects.get(id=process_qr_value, fiStatus=True)
            print(process_flows)

            parameters = Parameters.objects.filter(processflow=process_flows).exclude(
                inspection_type="Lab"
            )

            if not parameters.exists():
                return JsonResponse({"success": False, "error": "No parameters found."})

            param = parameters.order_by("created_at").first()
            response_data = {
                "name": param.parameter_name,
                "id": param.id,
                "TearDropNo": param.tear_drop_no,
                "ucl": param.ucl,
                "lcl": param.lcl,
                "parameter_type": param.inspection_type,
                "methodInspection": param.method_of_inspection,
                "manualStatus": (
                    param.manualStatus if param.inspection_type == "ShopFloor" else None
                ),
            }
            return JsonResponse({"success": True, "parameter": response_data})

        except ProcessFlow.DoesNotExist:
            CreateLog(request, 2, f"Invalid QR code: {process_qr_value}")
            return JsonResponse({"success": False, "message": "Invalid QR code."})

    CreateLog(request, 2, "Invalid request method for scanning process QR.")
    return JsonResponse({"success": False, "message": "Invalid request method."})


# pylint: disable=R0801
def FiNextParameter(request, work_order_id):
    """Get next FI process parameter."""
    if request.method == "POST":
        current_parameter_id = request.POST.get("process_id")

        try:
            current_parameter = Parameters.objects.get(id=current_parameter_id)

            process_flow = current_parameter.processflow

            parameters = (
                Parameters.objects.filter(
                    processflow=process_flow,
                    created_at__gt=current_parameter.created_at,
                )
                .exclude(inspection_type="Lab")
                .order_by("created_at")
            )

            for param in parameters:

                response_data = {
                    "name": param.parameter_name,
                    "id": param.id,
                    "TearDropNo": param.tear_drop_no,
                    "ucl": param.ucl,
                    "lcl": param.lcl,
                    "parameter_type": param.inspection_type,
                    "methodInspection": param.method_of_inspection,
                    "manualStatus": (
                        param.manualStatus
                        if param.inspection_type == "Visual"
                        else None
                    ),
                }

                return JsonResponse({"success": True, "parameter": response_data})

            else:
                return JsonResponse({"success": False, "message": "redirect"})

        except Parameters.DoesNotExist:
            CreateLog(
                request,
                2,
                (
                    f"Current parameter not found: {current_parameter_id} "
                    f" for Work Order ID {work_order_id}"
                ),
            )
            return JsonResponse(
                {"success": False, "message": "Current parameter not found."}
            )

    else:
        CreateLog(
            request,
            2,
            "Invalid request method for getting next parameter.",
        )
        return JsonResponse({"success": False, "message": "Invalid request method"})


def check_inspection(request):
    workorder_id = request.GET.get("workorder")

    inspection = HundredPercentInspection.objects.filter(
        workorder_id=workorder_id
    ).first()

    if inspection and inspection.is_completed:
        return JsonResponse({"block": True, "message": "Inspection already completed"})

    return JsonResponse({"block": False})


@csrf_exempt
def create_inspection(request):
    data = json.loads(request.body)

    workorder_id = data["workorder"]
    param_type = data["param_type"]

    workorder = WorkOrderNumber.objects.get(id=workorder_id)

    inspection, _ = HundredPercentInspection.objects.get_or_create(
        workorder=workorder,
        defaults={
            "quantity": workorder.perWorkOrderQuantity,
            "param_type": param_type,
            "current_quantity_index": 0,
            "current_param_index": 0,
        },
    )

    return JsonResponse(
        {
            "inspection_id": str(inspection.id),
            "param_type": inspection.param_type,
            "quantity": inspection.quantity,
        }
    )


def resume_inspection(request):
    workorder_id = request.GET.get("workorder")
    process_qr = request.GET.get("process_qr")

    try:
        inspection = HundredPercentInspection.objects.get(
            workorder_id=workorder_id, is_completed=False
        )
    except HundredPercentInspection.DoesNotExist:
        return JsonResponse({"resume": False})

    processflow = ProcessFlow.objects.get(id=process_qr)
    parameters = list(processflow.ParameterProcess.all())

    # Get current parameter
    try:
        param = parameters[inspection.current_param_index]
    except IndexError:
        return JsonResponse({"resume": False})

    return JsonResponse(
        {
            "resume": True,
            "piece": inspection.current_quantity_index + 1,
            "total": inspection.quantity,
            "parameter": {
                "id": str(param.id),
                "name": param.parameter_name,
                "tearDropNo": param.tear_drop_no,
                "ucl": param.ucl,
                "lcl": param.lcl,
                "inspection_type": param.inspection_type,
                "methodInspection": param.method_of_inspection,
                "isQrcode": param.isQrcode,
                "isSubmit": param.isSubmit,
            },
        }
    )


def get_next_inspection_entry(request):
    workorder_id = request.GET.get("workorder")
    process_qr = request.GET.get("process_qr")

    inspection = HundredPercentInspection.objects.get(workorder_id=workorder_id)

    if inspection.is_completed:
        return JsonResponse({"done": True})

    processflow = ProcessFlow.objects.get(id=process_qr)
    parameters = list(processflow.ParameterProcess.all())

    # ---------- SINGLE ----------
    if inspection.param_type == "Single":
        param = parameters[inspection.current_param_index]

    # ---------- MULTIPLE ----------
    else:
        param = parameters[inspection.current_param_index]

    return JsonResponse(
        {
            "piece": inspection.current_quantity_index + 1,
            "total": inspection.quantity,
            "parameter": {
                "id": str(param.id),
                "name": param.parameter_name,
                "tearDropNo": param.tear_drop_no,
                "ucl": param.ucl,
                "lcl": param.lcl,
                "inspection_type": param.inspection_type,
                "methodInspection": param.method_of_inspection,
                "isQrcode": param.isQrcode,
                "isSubmit": param.isSubmit,
            },
        }
    )


def get_shift(timestamp=None):
    """Determine shift based on timestamp."""
    if timestamp:
        dt = datetime.fromtimestamp(timestamp, tz=timezone.get_current_timezone())
    else:
        dt = timezone.now().astimezone()

    first_shift_start = dt.replace(hour=8, minute=0, second=0, microsecond=0)
    first_shift_end = dt.replace(hour=16, minute=0, second=0, microsecond=0)
    second_shift_start = dt.replace(hour=16, minute=0, second=0, microsecond=0)
    second_shift_end = dt.replace(hour=1, minute=0, second=0, microsecond=0)

    if first_shift_start <= dt < first_shift_end:
        return "I"
    if second_shift_start <= dt or dt < second_shift_end:
        return "II"
    return "III"


@csrf_exempt
def submit_inspection_entry(request):
    data = json.loads(request.body)

    workorder_id = data["workorder"]
    parameter_id = data["parameter_id"]

    inspection = HundredPercentInspection.objects.get(workorder_id=workorder_id)
    param = Parameters.objects.get(id=parameter_id)  # ✅ MOVE UP

    # ---- Actual Value ----
    actual_val = data.get("actualValue")
    try:
        actual_val = float(actual_val)
    except (TypeError, ValueError):
        actual_val = None

    status = "NOT OK"  # ✅ default

    if actual_val is not None and param.lcl is not None and param.ucl is not None:
        if param.lcl <= actual_val <= param.ucl:
            status = "OK"

    dt = timezone.now().astimezone()

    # ---- Create Report ----
    HundredPercentReport.objects.create(
        inspection=inspection,
        processflows=param.processflow,
        quantity_index=inspection.current_quantity_index,
        parameter_name=param.parameter_name,
        tear_drop_no=param.tear_drop_no,
        actual_val=actual_val,
        status=status,  # ✅ calculated status
        actualStatus=data.get("actualStatus"),
        inspection_type=param.inspection_type,
        method_of_inspection=param.method_of_inspection,
        employee_code=data.get("EmployeeCode"),
        qrcode_value=data.get("qrcodeVal"),
        shift=get_shift(dt.timestamp()),
        date=dt.date(),
        time=dt.time(),
        is_completed=True,
    )

    parameters = list(param.processflow.ParameterProcess.all())

    # ---------- SINGLE ----------
    if inspection.param_type == "Single":
        inspection.current_quantity_index += 1

        if inspection.current_quantity_index >= inspection.quantity:
            inspection.current_quantity_index = 0
            inspection.current_param_index += 1

    # ---------- MULTIPLE ----------
    else:
        inspection.current_param_index += 1

        if inspection.current_param_index >= len(parameters):
            inspection.current_param_index = 0
            inspection.current_quantity_index += 1

    # ---------- FINISH ----------
    if inspection.current_quantity_index >= inspection.quantity:
        inspection.is_completed = True

    inspection.save()

    return JsonResponse({"done": inspection.is_completed})


def get_process_parameters(request):
    """Get process parameters for a given QR code."""
    process_qr = request.GET.get("process_qr")

    try:
        processflow = ProcessFlow.objects.get(id=process_qr)
        parameters = processflow.ParameterProcess.all()
        result = [
            {
                "id": param.id,
                "name": param.parameter_name,
                "tearDropNo": param.tear_drop_no,
            }
            for param in parameters
        ]
        return JsonResponse({"parameters": result})
    except ProcessFlow.DoesNotExist:
        return JsonResponse({"error": "Process not found"}, status=404)
