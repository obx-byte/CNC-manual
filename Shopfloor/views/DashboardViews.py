"""
Dashboard views for the Shopfloor app.
"""

from datetime import datetime, timedelta

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils.timezone import now

from ..models.WoModels import PartNo, WorkOrderNumber


def count_scan_status(parameter_data, start_date=None, end_date=None):
    """Count scan Status"""
    ok_count = not_ok_count = 0
    for _, parameters in parameter_data.items():
        for _, tear_drops in parameters.items():
            for _, scans in tear_drops.items():
                for scan in scans:
                    scan_date_str = scan.get("date")
                    try:
                        scan_date = datetime.strptime(scan_date_str, "%Y-%m-%d").date()
                    except (ValueError, TypeError):
                        scan_date = None

                    if start_date and end_date:
                        if not (scan_date and start_date <= scan_date <= end_date):
                            continue

                    status = scan.get("status") or scan.get("actualStatus")
                    if status == "OK":
                        ok_count += 1
                    elif status in ["NOT OK", "not_ok"]:
                        not_ok_count += 1
    return ok_count, not_ok_count


@login_required(login_url="signin")
def Dashboard(request, slug=None):
    """Dashboard Page for this software"""

    if "selected_project_id" in request.session:
        slug = slug or request.session["selected_project_id"]
        request.session["selected_project_id"] = slug
    elif slug:
        request.session["selected_project_id"] = slug
    else:
        return redirect("ProjectList")

    parts = PartNo.objects.filter(qmsproject__slug=slug)

    if request.method == "POST":
        part_id = request.POST.get("part_id")
        filter_type = request.POST.get("filter_type", "daily")
        today = now().date()

        if filter_type == "daily":
            start_date = today
            end_date = today + timedelta(days=1) - timedelta(seconds=1)
        elif filter_type == "weekly":
            start_date = today - timedelta(days=7)
            end_date = today
        elif filter_type == "monthly":
            start_date = today - timedelta(days=30)
            end_date = today
        else:
            start_date = end_date = None

        try:
            part = PartNo.objects.get(id=part_id)
        except PartNo.DoesNotExist:
            return JsonResponse({"error": "Part not found"}, status=404)

        work_orders = WorkOrderNumber.objects.filter(part=part)
        total_work_orders = work_orders.count()
        executed_work_orders = work_orders.exclude(parameterControlData={}).count()

        ok_count = not_ok_count = 0
        for work_order in work_orders:
            ok, not_ok = count_scan_status(
                work_order.parameterControlData, start_date, end_date
            )
            ok_count += ok
            not_ok_count += not_ok

        total_scans = ok_count + not_ok_count

        return render(
            request,
            "Dashboard/js/response.html",
            {
                "part_number": part.part_number,
                "part_description": part.part_desc,
                "total_work_orders": total_work_orders,
                "executed_work_orders": executed_work_orders,
                "total_scans": total_scans,
                "ok_count": ok_count,
                "not_ok_count": not_ok_count,
                "part": part,
                "csp_nonce": request.csp_nonce,
            },
        )

    total_work_orders = executed_work_orders = ok_count = not_ok_count = 0
    for part in parts:
        work_orders = WorkOrderNumber.objects.filter(part=part)
        total_work_orders += work_orders.count()
        executed_work_orders += work_orders.exclude(parameterControlData={}).count()

        for work_order in work_orders:
            ok, not_ok = count_scan_status(work_order.parameterControlData)
            ok_count += ok
            not_ok_count += not_ok

    total_scans = ok_count + not_ok_count

    return render(
        request,
        "Dashboard/dashboard.html",
        {
            "total_work_orders": total_work_orders,
            "executed_work_orders": executed_work_orders,
            "total_scans": total_scans,
            "ok_count": ok_count,
            "not_ok_count": not_ok_count,
            "parts": parts,
            "csp_nonce": request.csp_nonce,
        },
    )
