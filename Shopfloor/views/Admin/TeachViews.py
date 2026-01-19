"""Views for teaching probe values and submitting min/max values in the admin panel."""

import random
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from ...models.ProjectModels import PartNo
from ...models.OperationModels import (
    ProcessFlow,
    Parameters,
    ProbesParameters,
    ProbeTeachHistory,
)


@login_required(login_url="signin")
def TeachMaster(request, part_id):
    """Teach Master for that Part ID"""
    part = get_object_or_404(PartNo, id=part_id)

    processflows = ProcessFlow.objects.filter(part=part, mode="AUTO")
    parameters = Parameters.objects.filter(
        processflow__in=processflows, inspection_type="Multigauge"
    )

    for param in parameters:
        param.probes = list(ProbesParameters.objects.filter(parameter=param))

    return render(
        request,
        "Admin/TeachMaster.html",
        {
            "part": part,
            "processflows": processflows,
            "parameters": parameters,
        },
    )


def probe_values(request):
    """Return simulated probe values for a given parameter and mode."""
    process_id = request.GET.get("process_id")
    mode = request.GET.get("mode")  # 'min' or 'max'

    probes = ProbesParameters.objects.filter(parameter__processflow_id=process_id)

    response_data = {}
    for probe in probes:
        if mode == "min":
            response_data[str(probe.id)] = round(random.uniform(10.0, 15.0), 2)
        elif mode == "max":
            response_data[str(probe.id)] = round(random.uniform(15.1, 20.0), 2)

    return JsonResponse({"values": response_data})


@csrf_exempt
def submit_min(request):
    """Handle submission of minimum probe and manual values."""
    if request.method == "POST":

        param_id = request.POST.get("param_id")
        if not param_id:
            return JsonResponse({"error": "Parameter ID is required"}, status=400)

        probes = ProbesParameters.objects.filter(parameter_id=param_id)

        for probe in probes:
            probe_id_str = str(probe.id)

            min_probe_key = f"min_probe_value_{probe_id_str}"
            min_manual_key = f"min_manual_value_{probe_id_str}"

            min_probe_val = request.POST.get(min_probe_key)
            min_manual_val = request.POST.get(min_manual_key)

            # Save teach history for min value
            ProbeTeachHistory.objects.create(
                probe=probe, min_value=min_probe_val, max_value=None
            )

        return JsonResponse(
            {"status": "success", "message": "Min values saved successfully"}
        )

    return JsonResponse({"error": "Only POST allowed"}, status=405)


@csrf_exempt
def submit_max(request):
    """Handle submission of maximum probe and manual values."""
    if request.method == "POST":

        param_id = request.POST.get("param_id")
        if not param_id:
            return JsonResponse({"error": "Parameter ID is required"}, status=400)

        probes = ProbesParameters.objects.filter(parameter_id=param_id)

        for probe in probes:
            probe_id_str = str(probe.id)

            max_probe_key = f"max_probe_value_{probe_id_str}"
            max_manual_key = f"max_manual_value_{probe_id_str}"

            max_probe_val = request.POST.get(max_probe_key)
            max_manual_val = request.POST.get(max_manual_key)

            ProbeTeachHistory.objects.create(
                probe=probe, min_value=None, max_value=max_probe_val
            )

        return JsonResponse(
            {"status": "success", "message": "Max values saved successfully"}
        )

    return JsonResponse({"error": "Only POST allowed"}, status=405)
