"""Operator page views for QR scanning and parameter updates."""

import threading

import requests
from django.core.management import call_command
from django.http import JsonResponse
from django.shortcuts import render

from ...models.ExtraModels import BackgroundProcess, DeviceConfig, SSHLog
from ...models.WoModels import WorkOrderNumber


def ScanQrForWorkOrder(request):
    """Render QR scan page for work order."""

    return render(
        request,
        "Operator/InProcess/ScanQr.html",
        {"name": "operator", "csp_nonce": request.csp_nonce},
    )


def UpdateParameter(request):
    """Update parameters for work order and start remote command."""

    if request.method == "POST":
        work_order_id = request.POST.get("work_order_id")
        employee_code = request.POST.get("employee_code")
        print(work_order_id)
        user_ip = request.POST.get("user_ip")
        
        try:
            work_order = WorkOrderNumber.objects.get(workOrderNumber=work_order_id).id
        except WorkOrderNumber.DoesNotExist:
            return JsonResponse(
                {"status": "success", "message": "Work order not found."}, status=404
            )
        bg_process = BackgroundProcess.objects.get(client_ip=user_ip)
        bg_process.force_stop = False
        bg_process.save()

        def run_remote_command():
            call_command("RemoteCommand", user_ip)

        thread = threading.Thread(target=run_remote_command)
        thread.start()
        return render(
            request,
            "Operator/InProcess/UpdateParameter.html",
            {
                "work_order_id": work_order,
                "employee_code": employee_code,
                "name": "UpdateWorkOrder",
                "csp_nonce": request.csp_nonce,
            },
        )

    return render(request, "operator/scanqr.html")


# def UpdateParameter(request):
#     """Start remote process when work order is scanned."""
#     if request.method == "POST":
#         work_order_id = request.POST.get("work_order_id")
#         employee_code = request.POST.get("employee_code")
#         user_ip = request.POST.get("user_ip")

#         # 1️⃣ Validate work order
#         try:
#             workorder = WorkOrderNumber.objects.get(workOrderNumber=work_order_id)
#             work_order_id = workorder.id
#         except WorkOrderNumber.DoesNotExist:
#             return JsonResponse(
#                 {"status": "error", "message": "Work order not found"}, status=404
#             )

#         # 2️⃣ Reset flags
#         bg_process = BackgroundProcess.objects.get(client_ip=user_ip)
#         bg_process.force_stop = False
#         bg_process.is_running = True
#         bg_process.save()

#         # 3️⃣ Get device config
#         try:
#             device = DeviceConfig.objects.get(hostname=user_ip)
#         except DeviceConfig.DoesNotExist:
#             return JsonResponse(
#                 {"status": "error", "message": "Device not found"}, status=404
#             )

#         # 4️⃣ Background thread
#         def run_remote_command():
#             try:
#                 url = f"http://{device.hostname}:9090/start"
#                 response = requests.post(url, json={}, timeout=10)
#                 SSHLog.objects.create(
#                     hostname=device.hostname,
#                     command="start_serial_reader",
#                     stdout=(
#                         str(response.json()) if response.status_code == 200 else None
#                     ),
#                     stderr=None if response.status_code == 200 else response.text,
#                 )
#             except Exception as e:
#                 SSHLog.objects.create(
#                     hostname=device.hostname,
#                     command="start_serial_reader",
#                     stderr=str(e),
#                 )
#             finally:
#                 bg_process.is_running = False
#                 bg_process.save()

#         threading.Thread(target=run_remote_command, daemon=True).start()

#         # 5️⃣ Render template
#         return render(
#             request,
#             "Operator/InProcess/UpdateParameter.html",
#             {
#                 "work_order_id": work_order_id,
#                 "workorder": workorder,
#                 "employee_code": employee_code,
#                 "user_ip": user_ip,
#                 "name": "UpdateWorkOrder",
#                 "csp_nonce": request.csp_nonce,
#             },
#         )

#     return render(request, "operator/scanqr.html")


def FiScanQr(request):
    """Render QR scan page for final inspection."""

    return render(
        request, "Operator/FinalInspection/FiScanQr.html", {"name": "fiscanqr"}
    )


def FiUpdateParameter(request):
    """Update parameters for final inspection."""
    if request.method == "POST":
        work_order_id = request.POST.get("work_order_id")
        print(work_order_id)
        employee_code = request.POST.get("employee_code")
        print(employee_code)
        user_ip = request.POST.get("user_ip")

        try:
            work_orders = WorkOrderNumber.objects.get(workOrderNumber=work_order_id)
            work_order = work_orders.id

            WorkOrderQty = work_orders.perWorkOrderQuantity

        except WorkOrderNumber.DoesNotExist:
            return JsonResponse(
                {"status": "error", "message": "Work order not found."}, status=404
            )

        bg_process = BackgroundProcess.objects.get(client_ip=user_ip)
        bg_process.force_stop = False
        bg_process.save()

        def run_remote_command():
            call_command("RemoteCommand", user_ip)

        thread = threading.Thread(target=run_remote_command)
        thread.start()

        return render(
            request,
            "Operator/FinalInspection/FiUpdateParameter.html",
            {
                "work_order_id": work_order,
                "WorkOrderQty": WorkOrderQty,
                "employee_code": employee_code,
                "name": "FiUpdateWorkOrder",
            },
        )
    return render(request, "Operator/FinalInspection/FiUpdateParameter.html")


# def FiUpdateParameter(request):
#     """Update parameters for final inspection."""
#     if request.method == "POST":
#         work_order_id = request.POST.get("work_order_id")
#         employee_code = request.POST.get("employee_code")
#         user_ip = request.POST.get("user_ip")

#         try:
#             work_orders = WorkOrderNumber.objects.get(workOrderNumber=work_order_id)
#             work_order = work_orders.id

#             WorkOrderQty = work_orders.perWorkOrderQuantity

#         except WorkOrderNumber.DoesNotExist:
#             return JsonResponse(
#                 {"status": "error", "message": "Work order not found."}, status=404
#             )

#         bg_process = BackgroundProcess.objects.get(client_ip=user_ip)
#         bg_process.force_stop = False
#         bg_process.is_running = True
#         bg_process.save()

#         # 3️⃣ Get device config
#         try:
#             device = DeviceConfig.objects.get(hostname=user_ip)
#         except DeviceConfig.DoesNotExist:
#             return JsonResponse(
#                 {"status": "error", "message": "Device not found"}, status=404
#             )

#         # 4️⃣ Background thread
#         def run_remote_command():
#             try:
#                 url = f"http://{device.hostname}:9090/start"
#                 response = requests.post(url, json={}, timeout=10)
#                 SSHLog.objects.create(
#                     hostname=device.hostname,
#                     command="start_serial_reader",
#                     stdout=(
#                         str(response.json()) if response.status_code == 200 else None
#                     ),
#                     stderr=None if response.status_code == 200 else response.text,
#                 )
#             except Exception as e:
#                 SSHLog.objects.create(
#                     hostname=device.hostname,
#                     command="start_serial_reader",
#                     stderr=str(e),
#                 )
#             finally:
#                 bg_process.is_running = False
#                 bg_process.save()

#         threading.Thread(target=run_remote_command, daemon=True).start()

#         return render(
#             request,
#             "Operator/FinalInspection/FiUpdateParameter.html",
#             {
#                 "work_order_id": work_order,
#                 "WorkOrderQty": WorkOrderQty,
#                 "employee_code": employee_code,
#                 "name": "FiUpdateWorkOrder",
#             },
#         )
#     return render(request, "Operator/FinalInspection/FiUpdateParameter.html")


def MultigaugeScanQr(request):
    """Render QR scan page for multigauge."""

    return render(
        request,
        "Operator/multigauge/multiScanQr.html",
        {"name": "MGoperator"},
    )


def MultiGaugeUpdate(request):
    """Update parameters for work order and start remote command."""

    if request.method == "POST":
        work_order_id = request.POST.get("work_order_id")
        employee_code = request.POST.get("employee_code")
        user_ip = request.POST.get("user_ip")

        try:
            work_order = WorkOrderNumber.objects.get(workOrderNumber=work_order_id).id
        except WorkOrderNumber.DoesNotExist:
            return JsonResponse(
                {"status": "error", "message": "Work order not found."}, status=404
            )
        bg_process = BackgroundProcess.objects.get(client_ip=user_ip)
        bg_process.force_stop = False
        bg_process.save()

        def run_remote_command():
            call_command("RemoteCommand", user_ip)

        thread = threading.Thread(target=run_remote_command)
        thread.start()
        return render(
            request,
            "Operator/multigauge/updateMultigauge.html",
            {
                "work_order_id": work_order,
                "employee_code": employee_code,
                "csp_nonce": request.csp_nonce,
                "name": "MgUpdateWorkorder",
            },
        )

    return render(request, "Operator/multigauge/updateMultigauge.html")
