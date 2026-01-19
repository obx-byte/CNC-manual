import base64
import datetime
import json

import cv2
from django.http import JsonResponse, StreamingHttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from Shopfloor.models.CameraModels import MpiInspection
from Shopfloor.models.OperationModels import Parameters, ProcessFlow
from Shopfloor.models.WoModels import WorkOrderNumber

from .camera import LAST_SOCKET_DATA, cap, get_frame, paused


def cameraInspectionView(request):
    return render(request, "Operator/Camera/operator.html", {})


def submissionView(request):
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

    return render(
        request,
        "Operator/Camera/submission.html",
        {
            "work_order_id": work_order,
            "employee_code": employee_code,
            "name": "UpdateWorkOrder",
            "csp_nonce": request.csp_nonce,
        },
    )


@require_POST
def ProcessCheck(request):
    try:
        process_qr_value = request.POST.get("qr_code_value")
        work_order_id = request.POST.get("workorder_id")

        if not process_qr_value or not work_order_id:
            return JsonResponse(
                {"success": False, "message": "Missing Process QR or Work Order"},
                status=400,
            )

        # 🔹 Process Flow
        process_flow = ProcessFlow.objects.get(id=process_qr_value)

        # 🔹 Work Order
        work_order = WorkOrderNumber.objects.get(id=work_order_id)

        # 🔹 Parameters
        params = (
            Parameters.objects.filter(processflow=process_flow)
            .exclude(inspection_type="Lab")
            .order_by("created_at")
        )

        if not params.exists():
            return JsonResponse(
                {"success": False, "message": "No parameters found for this process"},
                status=404,
            )

        # 🔹 Return first parameter (as per your logic)
        param = params.first()

        return JsonResponse(
            {
                "success": True,
                "parameter": {
                    "id": str(param.id),
                    "name": param.parameter_name,
                    "type": param.inspection_type,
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
                },
            }
        )

    except ProcessFlow.DoesNotExist:
        return JsonResponse(
            {"success": False, "message": "Invalid Process QR"}, status=404
        )

    except WorkOrderNumber.DoesNotExist:
        return JsonResponse(
            {"success": False, "message": "Invalid Work Order"}, status=404
        )

    except Exception as e:
        # 🔴 Catch-all safety
        return JsonResponse({"success": False, "message": str(e)}, status=500)


""" Live Camera Feed View """


def mjpeg_generator():
    print("Starting MJPEG Generator")
    while True:
        frame = get_frame()
        if frame is None:
            continue

        ret, jpeg = cv2.imencode(".jpg", frame)

        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue
        _, jpeg = cv2.imencode(".jpg", frame)
        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + jpeg.tobytes() + b"\r\n"
        )


"""  Live Camera Stream View """


def camera_live(request):
    return StreamingHttpResponse(
        mjpeg_generator(), content_type="multipart/x-mixed-replace; boundary=frame"
    )


def camera_report_view(request):
    reports = MpiInspection.objects.all()

    report_list = []
    for r in reports:
        image_base64 = base64.b64encode(r.image).decode("utf-8")

        report_list.append(
            {
                "charge": r.charge_code,
                "part": r.part_code,
                "vendor": r.vendor_code,
                "batch": r.batch_code,
                "image_b64": image_base64,
                "date": r.date_created,
                "time": r.time,
                "status": r.status,
            }
        )

    return render(request, "Report\FI\cam-report.html", {"reports": report_list})


""" Capture Image View """


@csrf_exempt
def capture_image(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    try:
        frame = get_frame()
        if frame is None:
            return JsonResponse({"error": "Camera not ready"}, status=500)

        ok, buf = cv2.imencode(".jpg", frame)

        if not ok:
            return JsonResponse({"error": "Image encode failed"}, status=500)

        img_bytes = buf.tobytes()
        img_b64 = base64.b64encode(img_bytes).decode("utf-8")

        return JsonResponse({"image_base64": img_b64})

    except Exception as e:
        print("Capture error:", e)
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def camera_data(request):
    global LAST_SOCKET_DATA, paused
    if request.method == "POST":
        if request.body:
            try:
                data = json.loads(request.body.decode("utf-8"))
                LAST_SOCKET_DATA = data.get("data", LAST_SOCKET_DATA)
                paused = True
            except json.JSONDecodeError:
                pass

    if not LAST_SOCKET_DATA:
        return JsonResponse({"status": "waiting"})

    is_duplicate = MpiInspection.objects.filter(
        part_code=LAST_SOCKET_DATA[4:], batch_code=LAST_SOCKET_DATA[:4]
    ).exists()

    return JsonResponse(
        {
            "status": "duplicate" if is_duplicate else "ok",
            "charge_code": "A7152693506",
            "batch_code": LAST_SOCKET_DATA[:4],
            "part_code": LAST_SOCKET_DATA[4:],
            "vendor_code": "1609980",
        }
    )


"""Camera Inspection Page View"""


# @csrf_exempt
# def camera(request):
#     return render(request, "camera_inspection/camera.html")


""" Saved Camera Image + Camera"""


@csrf_exempt
def camera_save(request):
    global paused
    if request.method == "POST":
        data = json.loads(request.body)
        dt = datetime.datetime.now().time()
        image_bytes = base64.b64decode(data["image_base64"])
        gear_status = data["status"]

        MpiInspection.objects.create(
            batch_code=data["batch"],
            part_code=data["part"],
            charge_code=data["charge"],
            vendor_code=data["vendor"],
            status=gear_status,
            image=image_bytes,
            time=dt.strftime("%H:%M:%S"),
            date_created=datetime.datetime.now().date(),
        )
        if gear_status in ["OK", "NOT OK"]:
            paused = True

        return JsonResponse({"gear_status": gear_status})
