"""FOA parameter processing views for Shopfloor Operator app."""

# third-party
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from ...models.OperationModels import Parameters, ProcessFlow

# local
from ...models.WoModels import WorkOrderNumber
from ...utils.createLog import CreateLog

FOA_FIELD_MAPPING = {
    "forEvery24hrs": "forEvery24hrs",
    "productChange": "productChange",
    "majorBreakdown": "majorBreakdown",
    "fourMchange": "fourMchange",
}


def _get_foa_field(foa_mode: str) -> str | None:
    """Resolve model field for FOA mode."""
    return FOA_FIELD_MAPPING.get(foa_mode)


# pylint: disable=R0801
def _parameter_response(param: Parameters) -> dict:
    """Build JSON payload for Parameters instance."""
    return {
        "name": param.parameter_name,
        "id": param.id,
        "TearDropNo": param.tear_drop_no,
        "ucl": param.ucl,
        "lcl": param.lcl,
        "parameter_type": param.inspection_type,
        "methodInspection": param.method_of_inspection,
        # Manual status is only relevant on ShopFloor or Visual, depending
        # on which view is calling us—pass through whatever is on the model.
        "manualStatus": param.manualStatus,
    }


@require_POST
def check_foa_parameter(request):
    """Fetch first FOA parameter for selected mode."""
    process_qr_value: str = request.POST.get("qr_code_value", "")
    foa_mode: str = request.POST.get("foa_mode", "")

    foa_field = _get_foa_field(foa_mode)
    if foa_field is None:
        CreateLog(request, 2, f"Invalid FOA mode: {foa_mode}")
        return JsonResponse(
            {"success": False, "message": "Invalid FOA mode."}, status=400
        )

    process_flow = get_object_or_404(ProcessFlow, id=process_qr_value)

    parameters = (
        Parameters.objects.filter(processflow=process_flow, **{foa_field: True})
        .exclude(inspection_type="Lab")
        .order_by("created_at")
    )

    if not parameters:
        CreateLog(request, 2, "No more parameters to process for work order.")
        return JsonResponse({"success": False, "message": "No parameters are there."})

    # Return the *oldest* matching parameter.
    return JsonResponse(
        {"success": True, "parameter": _parameter_response(parameters[0])}
    )


@require_POST
def check_foa_next(request, work_order_id):
    """Fetch next FOA parameter for selected mode."""
    current_parameter_id: str = request.POST.get("parameter_id", "")
    foa_mode: str = request.POST.get("foa_mode", "")

    current_parameter = get_object_or_404(Parameters, id=current_parameter_id)
    process_flow = current_parameter.processflow
    work_order = get_object_or_404(WorkOrderNumber, id=work_order_id)

    foa_field = _get_foa_field(foa_mode)
    if foa_field is None:
        CreateLog(request, 2, f"Invalid FOA mode: {foa_mode}")
        return JsonResponse(
            {"success": False, "message": "Invalid FOA mode."}, status=400
        )

    parameters = (
        Parameters.objects.filter(
            processflow=process_flow,
            created_at__gt=current_parameter.created_at,
            **{foa_field: True},
        )
        .exclude(inspection_type="Lab")
        .order_by("created_at")
    )

    if parameters:
        # First parameter *after* the current one.
        next_param = parameters[0]
        return JsonResponse(
            {"success": True, "parameter": _parameter_response(next_param)}
        )

    # No more parameters - update work‐order state and ask the client to redirect.
    work_order.save()
    return JsonResponse({"success": False, "message": "redirect"})
