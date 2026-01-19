# pylint: disable=R0914,R0915
"""IndexViews for admin part number process and parameter creation/editing."""

import json
import traceback

from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from Accounts.models import Employee

from ...models.OperationModels import Parameters, ProbesParameters, ProcessFlow
from ...models.ProjectModels import PartNo
from ...utils.createLog import CreateLog


def Index(request, partno):
    """Create or update process flows and parameters for a part number."""
    partno_instance = get_object_or_404(PartNo, id=partno)

    if request.method == "POST":
        try:
            # Step 1: Update partno details
            update_partno_details(request, partno_instance)

            # Step 2: Create process flows + parameters
            create_process_flows(request, partno_instance)

            # Log and success
            CreateLog(
                request,
                0,
                f"Process and Parameters created for {partno_instance.part_number} Part Number",
            )
            messages.success(
                request, "Work Orders and Process Controls Created Successfully"
            )
            return redirect("WorkOrderBasedOnPart", part_id=partno_instance.id)

        except ValueError as e:
            CreateLog(request, 1, f"ValueError in Index view: {str(e)}")
            return JsonResponse({"error": str(e)}, status=400)

        except:
            tb = traceback.format_exc()
            CreateLog(request, 2, f"Unexpected error in Index view:\n{tb}")
            return JsonResponse({"error": "Something Went Wrong"}, status=500)

    context = {"partnos": partno_instance}
    return render(request, "Admin/index.html", context)


def update_partno_details(request, partno_instance):
    """Update basic partno fields from POST."""
    partno_instance.sapMaterialCode = request.POST.get("sapMaterialCode")
    partno_instance.control_plan_no = request.POST.get("control_plan_no")
    partno_instance.control_plan_rev_no = request.POST.get("control_plan_rev_no")
    partno_instance.production_order_qty = 0
    partno_instance.save()


def create_process_flows(request, partno_instance):
    """Create all process flows for this part."""
    names = request.POST.getlist("NewProcessName[]")
    components = request.POST.getlist("NewComponentNo[]")
    qcs = request.POST.getlist("NewQcCheckBox[]")
    descs = request.POST.getlist("NewDescription[]")
    fi_statuses = request.POST.getlist("NewFiStatus[]")
    modes = request.POST.getlist("OperationMode[]")

    for i, name in enumerate(names):
        if not name.strip():
            continue

        processflow = ProcessFlow.objects.create(
            part=partno_instance,
            operation_name=name.upper().strip(),
            description=descs[i].upper().strip(),
            drawing_part_no=components[i].upper().strip(),
            qc=(qcs[i] == "on") if i < len(qcs) else False,
            fiStatus=(
                (fi_statuses[i].strip().lower() == "on")
                if i < len(fi_statuses)
                else False
            ),
            mode=modes[i].upper().strip(),
        )

        # Step 2: Create parameters for this process
        create_parameters(request, processflow, i)


def create_parameters(request, processflow, process_index):
    """Create parameters for a given process flow."""
    names = request.POST.getlist(f"NewparameterName{process_index+1}[]")
    tear_drop_nos = request.POST.getlist(f"NewTearDropNo{process_index+1}[]")
    inspections = request.POST.getlist(f"NewparameterInspection{process_index+1}[]")
    types = request.POST.getlist(f"NewparameterType{process_index+1}[]")
    freqs = request.POST.getlist(f"frequencyCriteria{process_index+1}[]")
    ucls = request.POST.getlist(f"NewExtraUcl{process_index+1}[]")
    lcls = request.POST.getlist(f"NewExtraLcl{process_index+1}[]")
    means = request.POST.getlist(f"NewExtraMean{process_index+1}[]")
    manuals = request.POST.getlist(f"NewExtraManualStatus{process_index+1}[]")
    criticals = request.POST.getlist(f"NewExtraCritical{process_index+1}[]")
    critical_types = request.POST.getlist(f"NewExtraCriticalType{process_index+1}[]")
    autos = request.POST.getlist(f"IsSubmitHidden{process_index+1}[]")
    qrcodes = request.POST.getlist(f"IsQrcodeHidden{process_index+1}[]")
    specs = request.POST.getlist(f"NewSpecificationHidden{process_index+1}[]")
    auto_ucls = request.POST.getlist(f"NewAutoMax{process_index+1}[]")
    auto_lcls = request.POST.getlist(f"NewAutoMin{process_index+1}[]")
    manual_ucls = request.POST.getlist(f"NewManualMax{process_index+1}[]")
    manual_lcls = request.POST.getlist(f"NewManualMin{process_index+1}[]")

    for j, name in enumerate(names):
        if not name.strip():
            continue

        param = Parameters.objects.create(
            processflow=processflow,
            parameter_name=name.capitalize(),
            tear_drop_no=tear_drop_nos[j].strip(),
            method_of_inspection=inspections[j].strip(),
            inspection_type=types[j].strip(),
            ucl=float(ucls[j]) if j < len(ucls) and ucls[j] else None,
            lcl=float(lcls[j]) if j < len(lcls) and lcls[j] else None,
            mean=float(means[j]) if j < len(means) and means[j] else None,
            frequency_criteria=freqs[j].strip(),
            manualStatus=manuals[j].strip() if types[j] == "Manual" else None,
            critical_parameter=(criticals[j] == "on") if j < len(criticals) else False,
            critical_parameter_type=(
                critical_types[j].strip() if j < len(critical_types) else None
            ),
            isSubmit=(autos[j] == "on") if j < len(autos) else False,
            isQrcode=(qrcodes[j] == "on") if j < len(qrcodes) else False,
        )

        create_probes(
            request,
            param,
            process_index,
            j,
            specs,
            auto_lcls,
            auto_ucls,
            manual_lcls,
            manual_ucls,
        )


def create_probes(
    request,
    parameter,
    process_index,
    param_index,
    specs,
    auto_lcls,
    auto_ucls,
    manual_lcls,
    manual_ucls,
):
    """Attach probes to a parameter."""
    probe_key = f"NewProbeName{process_index+1}{param_index+1}"
    raw_probe_data = request.POST.get(probe_key, "")

    try:
        parsed_data = json.loads(raw_probe_data)
    except json.JSONDecodeError:
        parsed_data = []

    probe_items = [
        item.get("value", "").strip().upper()
        for item in parsed_data
        if isinstance(item, dict) and item.get("value", "").strip()
    ]

    for probe in probe_items:
        ProbesParameters.objects.create(
            probe_name=probe,
            parameter=parameter,
            specification=(
                specs[param_index].strip() if param_index < len(specs) else ""
            ),
            minProbeValue=(
                auto_lcls[param_index].strip() if param_index < len(auto_lcls) else ""
            ),
            maxProbeValue=(
                auto_ucls[param_index].strip() if param_index < len(auto_ucls) else ""
            ),
            minManualvalue=(
                manual_lcls[param_index].strip()
                if param_index < len(manual_lcls)
                else ""
            ),
            maxManualvalue=(
                manual_ucls[param_index].strip()
                if param_index < len(manual_ucls)
                else ""
            ),
        )
