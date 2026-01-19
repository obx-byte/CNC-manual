"""MainInspViews for rendering inspection panels and process lists."""

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from Accounts.models import Employee
from Shopfloor.utils.createLog import CreateLog

from ...models.OperationModels import ProcessFlow
from ...models.ProjectModels import PartNo, ProductionOrderQty


@login_required(login_url="signin")
def InspectionPanel(request):
    """Render the inspection panel page for the selected project."""

    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id in ["2", "3", "4", "5", "6"]:

        slug = request.session.get("selected_project_id")
        if not slug:
            return redirect("ProjectList")

        parts = PartNo.objects.filter(qmsproject__slug=slug)
        return render(
            request,
            "Inspection/Insp-PartNoWise.html",
            {
                "parts": parts,
                "name": "inspectionPlan",
            },
        )

    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def ProductionInspectPanel(request, part_id):
    """Render the production inspection panel for a given part."""
    part = get_object_or_404(PartNo, id=part_id)

    productions = ProductionOrderQty.objects.filter(part_no=part)

    return render(
        request,
        "Inspection/Insp-PoWise.html",
        {
            "productions": productions,
            "part": part,
        },
    )


@login_required(login_url="signin")
def ProcessList(request, part_id):
    """Render the process list page for a given part."""

    part_id = get_object_or_404(PartNo, id=part_id)

    processflows = (
        ProcessFlow.objects.filter(part=part_id)
        .exclude(fiStatus=True)
        .order_by("created_at")
    )

    return render(
        request,
        "Inspection/Insp-OperationWise.html",
        {
            "processflows": processflows,
            "name": "processList",
            "part": part_id,
        },
    )
