# pylint: disable=R0801
"""AjaxViews module provides AJAX endpoints for admin operations."""

import json

# import requests
import traceback
from collections import defaultdict
from decimal import Decimal
from uuid import UUID

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from ...models.InvoiceModels import BatchNo
from ...models.OperationModels import Parameters, ProcessFlow
from ...models.ProjectModels import PartNo, QmsProject
from ...models.WoModels import WorkOrderNumber
from ...services import callBapi
from ...utils.createLog import CreateLog

# from Shopfloor.services.updateToSap import UpdateToSAP


def get_process_machine_data(request):
    """Get process and machine data from SAP material code."""

    if request.method == "POST":
        try:
            material = request.POST.get("sapMaterialCode")
            plantCode = request.POST.get("plantCode")

            if not material or not plantCode:
                return JsonResponse({"error": "Missing required fields"}, status=400)

            # csrf_token = request.COOKIES.get("csrftoken")
            # sessionid = request.COOKIES.get("sessionid")

            # response = requests.post(
            #     "http://10.17.19.44:8013/api/call-bapi/",
            #     json={
            #         "bapi": "ZPP_FM_MATWORKCENTER_DET",
            #         "params": {
            #             "PLANT": plantCode,
            #             "OLD_MATERIAL": material,
            #             "LV_FLAG": "M"
            #         }
            #     },
            #     headers={
            #         "Content-Type": "application/json",
            #         "X-CSRFToken": csrf_token
            #     },
            #     cookies={
            #         "csrftoken": csrf_token,
            #         "sessionid": sessionid
            #     }
            # )

            # if response.status_code == 200:
            #     process_input_data = response.json()
            # else:
            #     return JsonResponse({"error": "Failed to fetch data from BAPI API"}, status=500)

            process_input_data = callBapi.call_bapi(
                "ZPP_FM_MATWORKCENTER_DET",
                {"PLANT": plantCode, "OLD_MATERIAL": material, "LV_FLAG": "M"},
            )

            process_data = process_input_data["data"].get("IT_WORKCENTER_DET", [])
            process_result = [
                {
                    "MATERIAL": item["MATERIAL"],
                    "WORK_CENTER": item["WORK_CENTER"],
                    "DESCRIPTION": item.get("DESCRIPTION", ""),
                }
                for item in process_data
            ]

            machine_data = []
            process_dict = {}

            for entry in process_result:
                process_name = entry["MATERIAL"]
                description = entry.get("DESCRIPTION", "")

                if process_name not in process_dict:
                    process_dict[process_name] = {
                        "description": description,
                    }

            for process, details in process_dict.items():
                machine_data.append(
                    {
                        "process_name": process,
                        "description": details.get("description", ""),
                    }
                )

            # machine_data = [
            #     {"process_name": "BFLG031", "description": "BFLG031"},
            #     {"process_name": "BFLG031030", "description": "031-CNC OPERATION"},
            #     {"process_name": "BFLG031040", "description": "031-DEBURRING"},
            #     {
            #         "process_name": "BFLG031050",
            #         "description": "031-MAGNETIC PARTICLE INSPECTION",
            #     },
            #     {"process_name": "BFLG031060", "description": "031-BLACKENING"},
            # ]

            return JsonResponse({"machine_data": machine_data})

        except:
            CreateLog(request, 2, traceback.format_exc())
            return JsonResponse({"error": "Something Went Wrong"}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=400)


def get_work_order_data(request):
    """Get and update work order data from SAP."""

    if request.method == "POST":
        try:
            material = request.POST.get("sapMaterialCode")
            plantCode = request.POST.get("plantCode")

            if not material or not plantCode:
                return JsonResponse({"error": "Missing required fields"}, status=400)

            # Step 1: Fetch work order data
            wo_input_data = callBapi.call_bapi(
                "ZPP_FM_MATWORKCENTER_DET",
                {"PLANT": plantCode, "OLD_MATERIAL": material, "LV_FLAG": "W"},
            )

            response_type = wo_input_data["data"]["RETURN"]["TYPE"]
            if response_type == "E":
                return JsonResponse(
                    {"error": wo_input_data["data"]["RETURN"]["MESSAGE"]}, status=400
                )

            wo_data = wo_input_data["data"].get("IT_PENDWO_DET", [])

            wo_result = [
                {
                    "WONUM": item["WONUM"],
                    "INPUT_BATCH": item["INPUT_BATCH"],
                    "WOQTY": item["WOQTY"],
                }
                for item in wo_data
            ]

            total_qty = int(sum(float(item["WOQTY"]) for item in wo_result))

            for item in wo_data:
                item["TR_FLAG"] = "X"

            update_response_for_wo = callBapi.call_bapi(
                "ZPP_FM_MATWORKCENTER_DET",
                {
                    "PLANT": plantCode,
                    "OLD_MATERIAL": material,
                    "LV_FLAG": "R",
                    "IT_PENDWO_DET": wo_data,
                },
            )

            return JsonResponse({"wo_data": wo_result, "total_qty": total_qty})

        except:
            CreateLog(request, 2, traceback.format_exc())
            return JsonResponse({"error": "Something Went Wrong"}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=400)


@require_POST
def check_work_order(request):
    """Check which work order numbers from tags already exist."""
    try:
        data = json.loads(request.body)
        tags = data.get("tags", [])

        existing_work_orders = WorkOrderNumber.objects.filter(
            workOrderNumber__in=tags
        ).values_list("workOrderNumber", flat=True)

        return JsonResponse({"existingTags": list(existing_work_orders)})

    except:
        CreateLog(request, 2, traceback.format_exc())
        return JsonResponse({"error": "Something went Wrong"}, status=400)


@require_POST
def create_part_no(request, slug):
    """Create a new part number and associate with a project."""
    if request.headers.get("x-requested-with") != "XMLHttpRequest":
        CreateLog(
            request,
            2,
            f"Invalid request headers for creating part number in project {slug}.",
        )
        return JsonResponse(
            {"success": False, "message": "Invalid request headers."},
            status=400,
        )

    part_no = request.POST.get("part_no")
    part_desc = request.POST.get("part_desc")

    if not part_no or not part_desc:
        return JsonResponse(
            {
                "success": False,
                "message": "Both part number and description are required.",
            },
            status=400,
        )

    try:
        project = get_object_or_404(QmsProject, slug=slug)

        new_part = PartNo(part_number=part_no, part_desc=part_desc, qmsproject=project)
        new_part.save()

        CreateLog(
            request,
            0,
            f"Successfully created part number {part_no} for project {slug}.",
        )

        return JsonResponse(
            {"success": True, "message": "Part number created successfully!"}
        )
    except:
        CreateLog(
            request,
            2,
            f"Error creating part number {part_no} for project {slug}: {traceback.format_exc()}",
        )
        return JsonResponse(
            {"success": False, "message": "Something Went Wrong"},
            status=500,
        )


def edit_process(request, process_id):
    """Edit the process name and component number."""
    if request.method == "POST":
        process = get_object_or_404(ProcessFlow, id=process_id)
        partno = process.part.part_number
        process_name = request.POST.get("process_name")
        component_no = request.POST.get("component_number")

        process.operation_name = process_name.upper().strip()
        process.drawing_part_no = component_no

        process.save()

        CreateLog(
            request,
            0,
            f"Process Edited for Part Number -- {partno} ",
        )

        return JsonResponse(
            {"success": True, "message": "Process updated successfully."}
        )
    return JsonResponse(
        {"success": False, "message": "Invalid request method."},
        status=405,
    )


@require_POST
def edit_parameter(request, parameter_id):
    """Edit the details of a parameter."""
    parameter = get_object_or_404(Parameters, id=parameter_id)
    part_no = parameter.processflow.part.part_number

    parameter.tear_drop_no = request.POST.get("tear_drop_no")
    parameter.parameter_name = request.POST.get("parameter_name", "").capitalize()
    parameter.method_of_inspection = request.POST.get("methodInspection")
    parameter.ucl = request.POST.get("ucl")
    parameter.lcl = request.POST.get("lcl")
    parameter.mean = request.POST.get("mean")

    parameter.save()

    CreateLog(request, 0, f"Parameter Edited for Part Number -- {part_no}")

    return JsonResponse({"success": True, "message": "Parameter updated successfully."})


@require_POST
def delete_parameter(request, parameter_id):
    """Delete a parameter by its ID."""
    try:
        parameter = Parameters.objects.get(id=parameter_id)
        part_no = parameter.processflow.part.part_number

        parameter.delete()

        CreateLog(request, 0, f"Parameter Deleted for Part Number -- {part_no}")
        return JsonResponse({"message": "Parameter deleted successfully."})

    except:
        CreateLog(request, 2, traceback.format_exc())
        return JsonResponse({"error": "Something Went Wrong"}, status=500)


@require_POST
def add_parameter(request):
    """Add a new parameter to a process flow."""
    try:
        data = json.loads(request.body)

        process_flow_id = data.get("process_flow_id")
        if not process_flow_id:
            return JsonResponse({"error": "Process flow ID is required."}, status=400)

        try:
            process_flow_uuid = UUID(process_flow_id)
        except ValueError:
            return JsonResponse(
                {"error": "Invalid process flow ID format."}, status=400
            )

        process_instance = get_object_or_404(ProcessFlow, id=process_flow_uuid)
        part_no = process_instance.part.part_number

        new_parameter = Parameters(
            tear_drop_no=data.get("tearDropNo"),
            processflow=process_instance,
            parameter_name=data.get("parameter_name"),
            method_of_inspection=data.get("methodInspection"),
            inspection_type=data.get("parameter_type"),
            ucl=data.get("ucl"),
            lcl=data.get("lcl"),
            mean=data.get("mean"),
            manualStatus=data.get("manual_status"),
        )
        new_parameter.save()

        CreateLog(request, 0, f"Parameter Added for Part Number -- {part_no}")

        return JsonResponse({"message": "Parameter added successfully."})

    except:
        CreateLog(request, 2, traceback.format_exc())
        return JsonResponse({"error": "Something Went Wrong"}, status=500)


def update_part_and_parameters(part, additional_qty):
    """Handle submission of work order numbers and update records."""

    part.production_order_qty = str(
        int(part.production_order_qty) + int(additional_qty)
    )
    part.save()


def process_work_orders(part, work_order_data):
    """Handle submission of work order numbers and update records."""

    # Aggregate batch quantities first
    batch_qty_map = defaultdict(Decimal)
    for item in work_order_data:
        batch = item["INPUT_BATCH"]
        qty = Decimal(item["WOQTY"])
        batch_qty_map[batch] += qty

    # Save/update BatchNo and create WorkOrderNumber
    for item in work_order_data:
        batch = item["INPUT_BATCH"]
        batchno_instance, _ = BatchNo.objects.get_or_create(batch_no=batch)
        batchno_instance.batch_qty = batch_qty_map[batch]
        batchno_instance.save()

        WorkOrderNumber.objects.create(
            part=part,
            batch_no=batchno_instance,
            workOrderNumber=item["WONUM"],
            perWorkOrderQuantity=int(float(item["WOQTY"])),
        )


@require_POST
def work_order_submission(request):
    """Handle submission of work order numbers and update records."""
    try:
        data = json.loads(request.POST.get("workOrderNumbers12", "[]"))
        part_id = request.POST.get("part_id")
        production_order_qty = request.POST.get("production_order_qty")

        if not part_id or not data:
            return JsonResponse(
                {"error": "Missing part_id or work order data."}, status=400
            )

        part = get_object_or_404(PartNo, id=part_id)

        # Update Part and Parameters
        update_part_and_parameters(part, production_order_qty)

        # Process Work Orders
        process_work_orders(part, data)

        return JsonResponse(
            {"success": True, "message": "Work orders saved successfully!"}
        )

    except:
        CreateLog(request, 2, traceback.format_exc())
        return JsonResponse({"error": "Something Went Wrong"}, status=500)
