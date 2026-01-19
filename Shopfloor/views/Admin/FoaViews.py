"""FoaViews for FOA parameter tuning and update in Admin panel."""

import json
import traceback
import uuid

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render

from Accounts.models import Employee
from Shopfloor.utils.createLog import CreateLog

from ...models.OperationModels import Parameters, ProcessFlow
from ...models.ProjectModels import PartNo


@login_required(login_url="signin")
def FoaParametersTuning(request, part_id):
    """Render the FOA parameter tuning page for a part number."""

    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id in ["4", "5", "6"]:

        part_id = PartNo.objects.get(id=part_id)

        processflow = (
            ProcessFlow.objects.filter(part=part_id)
            .exclude(fiStatus=True)
            .order_by("created_at")
        )

        parameters = Parameters.objects.filter(processflow__in=processflow)

        return render(
            request,
            "Admin/foa.html",
            {
                "parameters": parameters,
                "part_id": part_id,
                "csp_nonce": request.csp_nonce,
                "processflows": processflow,
            },
        )

    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def update_FOA_Parameters(request):
    """Update FOA parameters for a part number."""
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            part_id = data.get("part_id")
            process_id = data.get("process_id")
            update_existing = data.get("update_existing", [])
            add_new = data.get("add_new", [])

            if not part_id or not process_id:
                return JsonResponse(
                    {"message": "Missing part_id or process_id", "status": False},
                    status=400,
                )

            part = PartNo.objects.get(id=part_id)
            processflow = ProcessFlow.objects.get(id=process_id, part=part)

            with transaction.atomic():
                # --- 1. Update existing parameters ---
                for param_data in update_existing:
                    try:
                        param_uuid = uuid.UUID(param_data["id"])
                        parameter = Parameters.objects.get(
                            id=param_uuid, processflow=processflow
                        )

                        parameter.forEvery24hrs = param_data.get("forEvery24hrs", False)
                        parameter.productChange = param_data.get("productChange", False)
                        parameter.majorBreakdown = param_data.get(
                            "majorBreakdown", False
                        )
                        parameter.fourMchange = param_data.get("fourMchange", False)
                        parameter.save()
                    except (Parameters.DoesNotExist, ValueError, KeyError):
                        pass
                # --- 2. Add new parameters ---
                for param_data in add_new:
                    inspection_type = param_data.get("inspection_type")
                    ucl = param_data.get("usl")
                    lcl = param_data.get("lsl")

                    if inspection_type in ["Lab", "Shopfloor"]:
                        mean = (
                            (ucl + lcl) / 2
                            if ucl is not None and lcl is not None
                            else None
                        )
                        manualStatus = ""
                    elif inspection_type == "Visual":
                        mean = ""
                        manualStatus = "Not Ok"
                    else:
                        mean = None
                        manualStatus = ""

                    Parameters.objects.create(
                        processflow=processflow,
                        tear_drop_no=param_data.get("tear_drop_no"),
                        parameter_name=param_data.get("parameter_name"),
                        method_of_inspection=param_data.get("method_of_inspection"),
                        inspection_type=inspection_type,
                        ucl=ucl,
                        lcl=lcl,
                        manualStatus=manualStatus,
                        mean=mean,
                        forEvery24hrs=param_data.get("forEvery24hrs", False),
                        productChange=param_data.get("productChange", False),
                        majorBreakdown=param_data.get("majorBreakdown", False),
                        fourMchange=param_data.get("fourMchange", False),
                    )

            CreateLog(
                request,
                0,
                f"FOA Parameters Updated for Part {part.part_number} "
                f"in Process {processflow.operation_name}",
            )

            return JsonResponse(
                {
                    "message": "Updated successfully",
                    "status": True,
                    "redirect_url": "/listpart",
                }
            )

        except:
            CreateLog(
                request,
                2,
                f"Error updating FOA Parameters for Part {part_id}: {traceback.format_exc()}",
            )
            return JsonResponse(
                {"message": f"Error: {traceback.format_exc()}", "status": False},
                status=400,
            )

    return JsonResponse(
        {"message": "Invalid request method", "status": False}, status=400
    )
