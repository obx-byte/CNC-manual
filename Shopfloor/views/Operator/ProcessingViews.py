# pylint:disable=R1705

"""Operator processing views."""

import traceback
from datetime import datetime, time  # ✅ Correct

from django.db.models import (
    ExpressionWrapper,
    F,
    IntegerField,
    Max,
    OuterRef,
    Subquery,
    Value,
)
from django.db.models.functions import Cast, Coalesce, Least
from django.http import JsonResponse

from Shopfloor.services.getMachineByProcess import get_machine_nos_by_process

from ...models.OperationModels import Parameters, ProcessFlow
from ...models.WoModels import ParameterControlEntry, WorkOrderNumber
from ...utils.createLog import CreateLog


def get_current_shift():
    """Get current shift number."""
    now = datetime.now().time()
    if time(8, 0) <= now < time(16, 30):
        return 1
    if time(16, 30) <= now or now < time(1, 0):
        return 2
    else:
        return 3


def parse_frequency_criteria(criteria):
    """Parse frequency criteria string."""
    try:
        start, interval = map(int, criteria.split("/"))
        return start, interval
    except:
        return 1, 1


def scan_process_qr(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Invalid request method."})

    try:
        process_qr_value = request.POST.get("qr_code_value")
        work_order_id = request.POST.get("workorder_id")

        process_flow = ProcessFlow.objects.get(id=process_qr_value)
        work_order = WorkOrderNumber.objects.get(id=work_order_id)
        part = process_flow.part
        production_qty = int(part.production_order_qty or 0)

        today = datetime.now().date()
        shift_label = {1: "I", 2: "II", 3: "III"}[get_current_shift()]

        # -------------------------------------
        # DB ONLY — LAST FREQUENCY FOR EACH PARAM
        # -------------------------------------
        last_freq_sq = (
            ParameterControlEntry.objects.filter(
                parameter_id=OuterRef("id"),
                processflow=process_flow,
                workorder__part=part,
                shift=shift_label,
                date=today,
            )
            .values("parameter_id")
            .annotate(last_f=Max("frequency"))
            .values("last_f")
        )

        # -------------------------------------
        # Only fetch DB fields needed + last frequency
        # -------------------------------------
        params = (
            Parameters.objects.filter(processflow=process_flow)
            .exclude(inspection_type="Lab")
            .annotate(
                last_entered=Coalesce(Subquery(last_freq_sq), Value(0)),
            )
            .order_by("created_at")
        )

        # -------------------------------------
        # Python interval + frequency calc
        # -------------------------------------
        for param in params:
            _, interval = parse_frequency_criteria(param.frequency_criteria)
            last_entered = param.last_entered or 0
            

            # Same logic as before: next target frequency
            next_target = min(
                ((last_entered // interval) + 1) * interval, production_qty
            )

            remaining_frequencies = list(range(last_entered + 1, next_target + 1))

            machine_nos = get_machine_nos_by_process(
                part.sapMaterialCode,
                part.qmsproject.plant.code,
                process_flow.operation_name,
            )

            if remaining_frequencies:

                return JsonResponse(
                    {
                        "success": True,
                        "parameter": {
                            "name": param.parameter_name,
                            "id": param.id,
                            "TearDropNo": param.tear_drop_no,
                            "ucl": param.ucl,
                            "lcl": param.lcl,
                            "parameter_type": param.inspection_type,
                            "methodInspection": param.method_of_inspection,
                            "manualStatus": (
                                param.manualStatus
                                if param.inspection_type == "ShopFloor"
                                else None
                            ),
                            "remaining_frequencies": remaining_frequencies,
                            "machineNumbers": machine_nos,
                        },
                    }
                )

        return JsonResponse(
            {"success": False, "message": "No parameters left for this shift."}
        )

    except Exception:
        CreateLog(request, 2, traceback.format_exc())
        return JsonResponse({"success": False, "message": "Internal server error."})


def get_next_parameter(request, work_order_id):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Invalid request method"})

    try:
        current_parameter_id = request.POST.get("parameter_id")

        current_parameter = Parameters.objects.get(id=current_parameter_id)
        process_flow = current_parameter.processflow
        work_order = WorkOrderNumber.objects.get(id=work_order_id)
        part = process_flow.part

        production_qty = int(part.production_order_qty or 0)

        today = datetime.now().date()
        current_shift = get_current_shift()
        shift_label = {1: "I", 2: "II", 3: "III"}[current_shift]

        # ----------------- CALCULATE INTERVAL MAP (NO SPLITPART, NO ORM SPLIT) -----------------
        interval_map = {}
        for p in Parameters.objects.filter(processflow=process_flow).exclude(
            inspection_type="Lab"
        ):
            try:
                interval_map[p.id] = int(str(p.frequency_criteria).split("/")[1])
            except:
                interval_map[p.id] = 1

        # ----------------- LAST FREQUENCY SUBQUERY -----------------
        last_freq_sq = (
            ParameterControlEntry.objects.filter(
                parameter_id=OuterRef("id"),
                processflow=process_flow,
                workorder__part=part,
                shift=shift_label,
                date=today,
            )
            .values("parameter_id")
            .annotate(last_f=Max("frequency"))
            .values("last_f")
        )

        # ----------------- MAIN QUERY -----------------
        params = (
            Parameters.objects.filter(
                processflow=process_flow,
                created_at__gt=current_parameter.created_at,
            )
            .exclude(inspection_type="Lab")
            .annotate(last_entered=Coalesce(Subquery(last_freq_sq), Value(0)))
            .order_by("created_at")
        )

        # ----------------- PURE PYTHON FILTER STEP -----------------
        for param in params:
            interval = interval_map.get(param.id, 1)
            last_entered = param.last_entered

            next_target = min(
                ((last_entered // interval) + 1) * interval, production_qty
            )
            remaining = next_target - last_entered

            if remaining > 0:
                remaining_frequencies = list(range(last_entered + 1, next_target + 1))

                return JsonResponse(
                    {
                        "success": True,
                        "parameter": {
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
                            "remaining_frequencies": remaining_frequencies,
                        },
                    }
                )

        return JsonResponse({"success": False, "message": "redirect"})

    except Exception:
        CreateLog(request, 2, traceback.format_exc())
        return JsonResponse({"success": False, "message": "Internal server error."})
