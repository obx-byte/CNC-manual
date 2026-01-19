"""MainViews for admin part, production, work order, and QR code listing."""

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db.models import (
    BooleanField,
    Case,
    DateTimeField,
    F,
    Max,
    OuterRef,
    Q,
    Subquery,
    Value,
    When,
)
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from Accounts.models import Employee

from ...models.OperationModels import Parameters, ProcessFlow
from ...models.ProjectModels import PartNo, QmsProject
from ...models.WoModels import WorkOrderNumber
from ...utils.createLog import CreateLog


# pylint: disable=R0801
def PartnoList(request):
    """List all part numbers for the selected project."""
    slug = request.session.get("selected_project_id")
    if not slug:
        return redirect("ProjectList")

    proj_list = get_object_or_404(QmsProject, slug=slug)

    # Base queryset (only for this project)
    base_qs = PartNo.objects.filter(qmsproject=proj_list)

    # Subquery: for a given partname, return the latest created_at (within the same project)
    latest_created_sq = (
        PartNo.objects.filter(qmsproject=proj_list, part_desc=OuterRef("part_desc"))
        .values("part_desc")
        .annotate(latest_created=Max("created_at"))
        .values("latest_created")
    )

    # Annotate each PartNo with latest_created and boolean is_latest
    partnos = (
        base_qs.annotate(
            latest_created=Subquery(latest_created_sq, output_field=DateTimeField())
        )
        .annotate(
            is_latest=Case(
                When(created_at=F("latest_created"), then=Value(True)),
                default=Value(False),
                output_field=BooleanField(),
            )
        )
        .order_by("-created_at")
    )

    return render(
        request,
        "Hub/partnoList.html",
        {
            "partnos": partnos,
            "slug": slug,
            "name": "partnoList",
            "csp_nonce": request.csp_nonce,
        },
    )


def WorkOrderBasedOnPart(request, part_id):
    """List all work orders for a given part number."""

    part_instance = get_object_or_404(PartNo, id=part_id)
    work_order_number = WorkOrderNumber.objects.only(
        "workOrderNumber", "part", "perWorkOrderQuantity", "qr_code"
    ).filter(part=part_instance)
    processflows = ProcessFlow.objects.filter(part=part_instance)
    parameters = Parameters.objects.filter(processflow__in=processflows)
    return render(
        request,
        "Hub/workorderList.html",
        {
            "workOrders": work_order_number,
            "name": "workOrderListQr",
            "part": part_instance,
            "processflows": processflows,
            "parameters": parameters,
        },
    )


def workorder_list_api(request, part_id):
    draw = int(request.GET.get("draw", 1))
    start = int(request.GET.get("start", 0))
    length = int(request.GET.get("length", 10))
    search_value = request.GET.get("search[value]", "")

    part = PartNo.objects.get(id=part_id)

    queryset = WorkOrderNumber.objects.filter(part=part)

    total_records = queryset.count()

    # 🔍 Search
    if search_value:
        queryset = queryset.filter(
            Q(workOrderNumber__icontains=search_value)
            | Q(part__partNo__icontains=search_value)
        )

    filtered_records = queryset.count()

    # 🔃 Ordering
    order_column_index = request.GET.get("order[0][column]")
    order_dir = request.GET.get("order[0][dir]")

    columns = [
        "part__part_number",
        "workOrderNumber",
        "perWorkOrderQuantity",
        "qr_code",
    ]

    if order_column_index is not None:
        column_name = columns[int(order_column_index)]
        if order_dir == "desc":
            column_name = f"-{column_name}"
        queryset = queryset.order_by(column_name)

    # 📄 Pagination
    queryset = queryset[start : start + length]

    data = []

    for wo in queryset:
        data.append(
            {
                "part": wo.part.part_number,
                "workOrderNumber": wo.workOrderNumber,
                "perWorkOrderQuantity": wo.perWorkOrderQuantity,
                "qr_code_url": wo.qr_code.url if wo.qr_code else "",
                "action": f"""
                    <button class="btn btn-sm btn-secondary view-qr-btn"
                            data-qr="{wo.qr_code.url}">
                        View
                    </button>
                """,
            }
        )

    return JsonResponse(
        {
            "draw": draw,
            "recordsTotal": total_records,
            "recordsFiltered": filtered_records,
            "data": data,
        }
    )


def print_qr_codes(request, part_id):
    """Render the QR code printing page for a part number."""

    part_instance = get_object_or_404(PartNo, id=part_id)

    processflows = ProcessFlow.objects.filter(part=part_instance)

    return render(
        request,
        "Hub/qrPrint.html",
        {
            # "part": part_instance,
            "processflows": processflows,
            "name": "PrintQr",
            "csp_nonce": request.csp_nonce,
        },
    )
