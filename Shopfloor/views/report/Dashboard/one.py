from datetime import timedelta

from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from Shopfloor.models.ProjectModels import PartNo
from Shopfloor.models.WoModels import ParameterControlEntry, WorkOrderNumber


def _get_filtered_pcd(slug, request):
    """
    Applies:
    ✅ Project filter
    ✅ Part filter
    ✅ Date range filter
    ✅ Default last 10 days if no date provided
    """

    qs = ParameterControlEntry.objects.filter(workorder__part__qmsproject__slug=slug)

    part_id = request.GET.get("part")
    from_date = request.GET.get("from")
    to_date = request.GET.get("to")

    # ✅ PART FILTER
    if part_id:
        qs = qs.filter(workorder__part_id=part_id)

    # ✅ DATE FILTER OR DEFAULT LAST 10 DAYS
    if from_date and to_date:
        qs = qs.filter(date__range=[from_date, to_date])
    else:
        to_dt = timezone.now().date()
        from_dt = to_dt - timedelta(days=10)
        qs = qs.filter(date__range=[from_dt, to_dt])

    return qs


def dashboard_summary_api(request, slug):

    pcd = _get_filtered_pcd(slug, request)

    all_work_orders = WorkOrderNumber.objects.filter(part__qmsproject__slug=slug)

    if request.GET.get("part"):
        all_work_orders = all_work_orders.filter(part_id=request.GET.get("part"))

    executed_work_orders = pcd.values("workorder_id").distinct().count()

    pieces = pcd.values("date", "shift", "frequency").annotate(
        bad=Count("id", filter=Q(status__in=["NOT OK", "not_ok"]))
    )

    total_scans = pieces.count()
    not_ok_count = pieces.filter(bad__gt=0).count()
    ok_count = pieces.filter(bad=0).count()

    return JsonResponse(
        {
            "total_work_orders": all_work_orders.count(),
            "executed_work_orders": executed_work_orders,
            "total_scans": total_scans,
            "ok_count": ok_count,
            "not_ok_count": not_ok_count,
        }
    )


def dashboard_shift_api(request, slug):

    qs = _get_filtered_pcd(slug, request)

    pieces = qs.values("shift", "date", "frequency").annotate(
        bad=Count("id", filter=Q(status__in=["NOT OK", "not_ok"]))
    )

    data = {}
    for p in pieces:
        shift = p["shift"]

        if shift not in data:
            data[shift] = {"total": 0, "ok": 0, "bad": 0}

        data[shift]["total"] += 1

        if p["bad"] > 0:
            data[shift]["bad"] += 1
        else:
            data[shift]["ok"] += 1

    result = [{"shift": k, **v} for k, v in sorted(data.items())]

    return JsonResponse({"data": result})


def dashboard_machine_api(request, slug):

    qs = _get_filtered_pcd(slug, request)

    # ✅ OPTIONAL MACHINE FILTER (only if frontend sends it)
    machines = request.GET.get("machines")
    if machines:
        machine_list = machines.split(",")
        qs = qs.filter(machineNumber__in=machine_list)
    # ✅ If no machines param → your old behavior continues unchanged

    pieces = qs.values("machineNumber", "date", "shift", "frequency").annotate(
        bad=Count("id", filter=Q(status__in=["NOT OK", "not_ok"]))
    )

    data = {}

    for p in pieces:
        machine = p["machineNumber"] or "NA"

        if machine not in data:
            data[machine] = {"total": 0, "ok": 0, "bad": 0}

        data[machine]["total"] += 1

        if p["bad"] > 0:
            data[machine]["bad"] += 1
        else:
            data[machine]["ok"] += 1

    return JsonResponse({"data": [{"machineNumber": k, **v} for k, v in data.items()]})


def dashboard_operation_api(request, slug):

    qs = _get_filtered_pcd(slug, request)

    pieces = qs.values(
        "processflow__operation_name", "date", "shift", "frequency"
    ).annotate(bad=Count("id", filter=Q(status__in=["NOT OK", "not_ok"])))

    data = {}

    for p in pieces:
        op = p["processflow__operation_name"]

        if op not in data:
            data[op] = {"total": 0, "ok": 0, "bad": 0}

        data[op]["total"] += 1

        if p["bad"] > 0:
            data[op]["bad"] += 1
        else:
            data[op]["ok"] += 1

    return JsonResponse({"data": [{"operation_name": k, **v} for k, v in data.items()]})


def dashboard_volume_trend_api(request, slug):

    qs = _get_filtered_pcd(slug, request)

    pieces = qs.values("date", "shift", "frequency").annotate(bad=Count("id"))

    data = {}
    for p in pieces:
        date = p["date"].strftime("%Y-%m-%d")
        data[date] = data.get(date, 0) + 1

    result = [{"date": k, "total": v} for k, v in sorted(data.items())]

    return JsonResponse({"data": result})


def dashboard_parts_performance_api(request, slug):

    qs = _get_filtered_pcd(slug, request)

    pieces = qs.values(
        "workorder__part__part_number", "date", "shift", "frequency"
    ).annotate(bad=Count("id", filter=Q(status__in=["NOT OK", "not_ok"])))

    data = {}

    for p in pieces:
        part = p["workorder__part__part_number"]

        if part not in data:
            data[part] = {"total": 0, "ok": 0, "bad": 0}

        data[part]["total"] += 1

        if p["bad"] > 0:
            data[part]["bad"] += 1
        else:
            data[part]["ok"] += 1

    top5 = sorted(data.items(), key=lambda x: x[1]["total"], reverse=True)[:5]

    return JsonResponse({"data": [{"part": k, **v} for k, v in top5]})


def dashboard_home(request, slug=None):

    if "selected_project_id" in request.session:
        slug = slug or request.session["selected_project_id"]
        request.session["selected_project_id"] = slug
    elif slug:
        request.session["selected_project_id"] = slug
    else:
        return redirect("ProjectList")

    parts = PartNo.objects.filter(qmsproject__slug=slug)
    all_work_orders = WorkOrderNumber.objects.filter(part__qmsproject__slug=slug)

    pcd_base = _get_filtered_pcd(slug, request)

    executed_work_orders = pcd_base.values("workorder_id").distinct().count()

    pieces = pcd_base.values("date", "shift", "frequency").annotate(
        bad=Count("id", filter=Q(status__in=["NOT OK", "not_ok"]))
    )

    context = {
        "slug": slug,
        "parts": parts,
        "total_work_orders": all_work_orders.count(),
        "executed_work_orders": executed_work_orders,
        "total_scans": pieces.count(),
        "ok_count": pieces.filter(bad=0).count(),
        "not_ok_count": pieces.filter(bad__gt=0).count(),
    }

    return render(request, "Dashboard/main_dashboard.html", context)
