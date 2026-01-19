"""Operator scan, employee verification, and process control views."""

import threading

from django.core.management import call_command
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from Accounts.models import Operator

from ...models.ExtraModels import BackgroundProcess, SampleRs232


def verify_employee(request):
    """Verify employee code and return name."""
    if request.method == "POST":
        operator_code = request.POST.get("employee_code", "")

        try:
            operator = Operator.objects.get(operator_code=operator_code)
            return JsonResponse(
                {"valid": True, "employee_name": operator.operator_name}
            )
        except Operator.DoesNotExist:
            return JsonResponse({"valid": False})

    return JsonResponse({"valid": False, "error": "Invalid request"}, status=400)


@csrf_exempt
def stop_process(request):
    """Stop background process for user IP."""
    user_ip = request.GET.get("user_ip")

    if not user_ip:
        return JsonResponse(
            {"status": "error", "message": "Missing user_ip"}, status=400
        )

    bg_process = BackgroundProcess.objects.filter(client_ip=user_ip).first()

    if not bg_process:
        return JsonResponse(
            {"status": "error", "message": "No background process found for this IP"},
            status=404,
        )

    bg_process.force_stop = True
    bg_process.is_running = False
    bg_process.save()
    return JsonResponse({"status": "success", "message": "Background process stopped."})


def get_client_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0]
    return request.META.get("REMOTE_ADDR")


@csrf_exempt  # Or use @require_POST with CSRF token properly handled
def start_remote_command(request):
    import json

    data = json.loads(request.body)
    user_ip = get_client_ip(request)

    try:
        bg_process = BackgroundProcess.objects.get(client_ip=user_ip)
        bg_process.force_stop = False
        bg_process.save()

        def run_remote_command():
            call_command("RemoteCommand", user_ip)

        thread = threading.Thread(target=run_remote_command)
        thread.start()

        return JsonResponse({"status": "started"})
    except BackgroundProcess.DoesNotExist:
        return JsonResponse({"error": "BackgroundProcess not found"}, status=404)


def SendDataInput(request):
    """Retrieve sample output data for user IP."""
    if request.method == "GET":
        user_ip = request.GET.get("user_ip")
        request_ip = request.META.get("HTTP_X_FORWARDED_FOR", "") or request.META.get(
            "REMOTE_ADDR", ""
        )

        if request_ip == user_ip:
            records = SampleRs232.objects.filter(client_ip=user_ip)
            if records.exists():
                data = records.last().data_resp
                records.delete()

                if isinstance(data, list) and data:
                    return JsonResponse({"data": data[0]})

                return JsonResponse(
                    {"error": "Data format invalid or empty."}, status=400
                )

            return JsonResponse({"error": "No data available"})

        return JsonResponse({"error": "IP mismatch"}, status=403)

    return JsonResponse({"error": "Invalid request method"}, status=400)
