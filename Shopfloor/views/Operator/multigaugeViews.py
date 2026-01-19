"""Multigauge Process Setup View"""

import traceback
from collections import defaultdict
from datetime import timedelta

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from Shopfloor.functions.GetShiftService import get_shift
from Shopfloor.models.ExtraModels import MultigaugeData

from ...models.OperationModels import Parameters, ProbesParameters, ProcessFlow
from ...models.WoModels import ProbeMeasurements, WorkOrderNumber
from ...utils.createLog import CreateLog


def MGProcessSetup(request):
    """Scan process QR and get next pending parameter based on frequency across parameters."""
    if request.method != "POST":
        CreateLog(request, 2, "Invalid request method for scanning process QR.")
        return JsonResponse({"success": False, "message": "Invalid request method."})

    process_qr_value = request.POST.get("qr_code_value")
    work_order_id = request.POST.get("workorder_id")

    try:
        process_flow = ProcessFlow.objects.get(id=process_qr_value)
    except ProcessFlow.DoesNotExist:
        CreateLog(request, 2, f"Invalid QR code: {process_qr_value}")
        return JsonResponse({"success": False, "message": "Invalid QR code."})

    try:
        WorkOrderNumber.objects.get(id=work_order_id)
    except WorkOrderNumber.DoesNotExist:
        CreateLog(request, 2, f"Work order not found: {work_order_id}")
        return JsonResponse(
            {"success": False, "message": "Work order not found."}, status=404
        )

    parameters = Parameters.objects.filter(
        processflow=process_flow, inspection_type="Multigauge"
    ).order_by("created_at")

    param_ids = [param.id for param in parameters]

    all_probes = ProbesParameters.objects.filter(parameter_id__in=param_ids)

    probes_by_param = defaultdict(list)
    for probe in all_probes:
        probes_by_param[probe.parameter_id].append(probe)

    parameter_list = []
    for param in parameters:
        probes = probes_by_param.get(param.id, [])
        probe_data = []
        for probe in probes:
            min_val = probe.minProbeValue
            max_val = probe.maxProbeValue

            # Normalize values
            if min_val in [None, "", "wait"] or max_val in [None, "", "wait"]:
                min_val = "wait"
                max_val = "wait"
            else:
                try:
                    min_val = str(float(min_val))
                    max_val = str(float(max_val))
                except ValueError:
                    min_val = "wait"
                    max_val = "wait"

            probe_data.append(
                {
                    "probe_id": str(probe.id),
                    "probe_name": probe.probe_name,
                    "minProbeValue": min_val,
                    "maxProbeValue": max_val,
                }
            )

        parameter_list.append(
            {
                "parameter_id": str(param.id),
                "parameter_name": param.parameter_name,
                "inspection_type": param.inspection_type,
                "method_of_inspection": param.method_of_inspection,
                "probe_parameters": probe_data,
            }
        )

    return JsonResponse({"success": True, "parameters": parameter_list})


def get_probe_values(request):
    """Get Probe Values"""
    latest_data = (
        MultigaugeData.objects.filter(
            timestamp__gte=timezone.now() - timedelta(seconds=10)
        )
        .order_by("-timestamp")
        .first()
    )

    if latest_data:
        return JsonResponse(latest_data.data, safe=False)

    return JsonResponse([], safe=False)


@require_POST
@csrf_exempt
def save_probe_value(request):
    """Save Probe Values"""

    try:
        workorder_id = request.POST.get("workorder_id")
        parameter_id = request.POST.get("parameter_id")
        probe_id = request.POST.get("probe_id")
        value = request.POST.get("value")
        employee_code = request.POST.get("employee_code")
        status = request.POST.get("status")

        # Validate required fields
        if not all([workorder_id, parameter_id, probe_id, value]):
            return JsonResponse(
                {"success": False, "message": "Missing required fields"}
            )

        # Get related objects
        workorder = get_object_or_404(WorkOrderNumber, id=workorder_id)
        probe = get_object_or_404(ProbesParameters, id=probe_id)
        dt = timezone.now().astimezone()
        shift = get_shift(dt.timestamp())

        # Get process from parameter
        process = probe.parameter.processflow.operation_name
        parameter = probe.parameter.parameter_name

        ProbeMeasurements.objects.create(
            work_order=workorder,
            process=process,
            parameter=parameter,
            probe=probe,
            value=value,
            date=dt.date(),
            time=dt.time(),
            shift=shift,
            status=status,
            operator=employee_code,
        )

        return JsonResponse(
            {
                "success": True,
                "message": "Value saved successfully",
            }
        )

    except WorkOrderNumber.DoesNotExist:
        return JsonResponse({"success": False, "message": "Work order not found"})
    except Parameters.DoesNotExist:
        return JsonResponse({"success": False, "message": "Parameter not found"})
    except ProbesParameters.DoesNotExist:
        return JsonResponse({"success": False, "message": "Probe not found"})
    except:
        return JsonResponse(
            {"success": False, "message": f"Error: {traceback.format_exc()}"}
        )


@csrf_exempt
def get_component_number(request):
    """Get Component Number"""

    workorder_id = request.GET.get("workorder_id")
    if not workorder_id:
        return JsonResponse({"success": False, "message": "Missing workorder_id"})
    try:
        WorkOrderNumber.objects.get(id=workorder_id)
        component_number = "243"
        return JsonResponse({"success": True, "component_number": component_number})
    except WorkOrderNumber.DoesNotExist:
        return JsonResponse({"success": False, "message": "Work order not found"})
