import base64
import datetime
import json
from django.core.files import File
import os
import numpy as np
import shutil
import cv2
from django.http import HttpResponse
from datetime import date,timedelta
from django.http import JsonResponse, StreamingHttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from Shopfloor.models.CameraModels import MpiInspection
from Shopfloor.models.OperationModels import Parameters, ProcessFlow
from Shopfloor.models.ProjectModels import PartNo
from .camera import LAST_SOCKET_DATA, cap, get_frame, paused

"""    File Structures """

BASE_HOME = os.path.expanduser("~") 
IMAGE_DIR = os.path.join(BASE_HOME, "Documents", "dist", "images")
RENAMED_DIR = os.path.join(BASE_HOME, "Documents", "dist", "renamed_images")

today = date.today()

year_folder = str(today.year)         
month_folder = today.strftime("%B")    
day_folder = today.strftime("%d")  

FINAL_DIR = os.path.join(
    RENAMED_DIR, year_folder,month_folder, day_folder
)



def cameraInspectionView(request):
    return render(request, "Operator/Camera/operator.html", {})


def submissionView(request):
    if request.method == "POST":
        part_number_id = request.POST.get("part_number_id")
        employee_code = request.POST.get("employee_code")
        user_ip = request.POST.get("user_ip")



        try:
            part_no = PartNo.objects.get(part_number=part_number_id).id
        except PartNo.DoesNotExist:
            return JsonResponse(
                {"status": "error", "message": "Part Number not found."}, status=404
            )

    return render(
        request,
        "Operator/Camera/submission.html",
        {
            "part_number_id": part_no,
            "employee_code": employee_code,
            "name": "UpdateWorkOrder",
            "csp_nonce": request.csp_nonce,
        },
    )







@require_POST
def ProcessCheck(request):
   
    try:
        process_qr_value = request.POST.get("qr_code_value")
        employee_code =request.POST.get("employee_code")
        part_number = request.POST.get("part_number_id")

       

        
        if not process_qr_value or not part_number:
            return JsonResponse(
                {"success": False, "message": "Missing Process QR or Work Order"},
                status=400,
            )
        
        process_flow = ProcessFlow.objects.get(id=process_qr_value)


        # 🔹 Part Number
        part_number =PartNo.objects.get(id=part_number)



        # 🔹 Parameters
        params = (
            Parameters.objects.filter(processflow=process_flow)
            .order_by("created_at")
        )
        if not params.exists():
            return JsonResponse(
                {"success": False, "message": "No parameters found for this process"},
                status=404,)
        


        

        param=params.first()


        

        return JsonResponse({
                "success": True,
                "parameter": {
                    "id": str(param.id),
                    "name": param.parameter_name,
                    "type": param.inspection_type,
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

    except PartNo.DoesNotExist:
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
        front = None
        back = None
        if r.Mpi_Front is not None:
            front = base64.b64encode(r.Mpi_Front).decode("utf-8")

        if r.Mpi_Back is not None:
            back = base64.b64encode(r.Mpi_Back).decode("utf-8")

            
     

        report_list.append(
            {
                
                "employee_code":r.employee_code,
                "part_number": r.part_number.part_number if r.part_number and r.part_number.part_number else "None"
, 
                "charge": r.charge_code,
                "month": r.part_code,
                "vendor": r.vendor_code,
                "batch": r.batch_code,
                "image_b64": image_base64,
                "front_mpi":front,
                "back_mpi":back,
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

"""   ocr and crack screen """
def camera_screen(request):
        return render(request, "Operator\Camera\partails\ocr.html")




""" Packing screen"""
def packing_review(request):
    return render(request,"Operator\Camera\partails\packing.html")





"""
>>> helper Method File check And Store It
"""

def check_mpi_images(batchno, partno):
    img1 = os.path.join(IMAGE_DIR, "1.jpg")
    img2 = os.path.join(IMAGE_DIR, "2.jpg")

    if not (os.path.isfile(img1) or os.path.isfile(img2)):
        return None, None

    front = cv2.imread(img1)
    back = cv2.imread(img2)

    if front is None or back is None:
        return None, None

    _, buf1 = cv2.imencode(".jpg", front)
    _, buf2 = cv2.imencode(".jpg", back)

    return buf1.tobytes(), buf2.tobytes()





        






""" Saved Camera Image """


@csrf_exempt
def camera_save(request):
    global paused
    if request.method == "POST":
        data = json.loads(request.body)
       
        dt = datetime.datetime.now().time()
        image_bytes = base64.b64decode(data["image_base64"])
        front_mpi,back_mpi=check_mpi_images(data['batch'],data['part'])

    
        if front_mpi is None or back_mpi is None:
                return JsonResponse(
                    {"error": "Waiting for MPI image",
                     "front_mpi":front_mpi is  None,
                     "back_mpi":back_mpi  is  None
                     },
                    status=400
                )

        gear_status = data["status"]
       

        part_obj = PartNo.objects.get(id=data['part_number'])
       

     
     
        MpiInspection.objects.create(
                employee_code=data['employee_code'],
                part_number=part_obj,
                batch_code=data["batch"],
                part_code=data["part"],
                charge_code=data["charge"],
                vendor_code=data["vendor"],
                status=gear_status,
                image=image_bytes,
                Mpi_Front= front_mpi,
                Mpi_Back=back_mpi,
                time=dt.strftime("%H:%M:%S"),
                date_created=datetime.datetime.now().date(),
            )
        os.makedirs(FINAL_DIR, exist_ok=True)

        new_img1 = os.path.join( FINAL_DIR, f"{data['batch']}-{data['part']}-01.jpg")
        new_img2 = os.path.join(FINAL_DIR, f"{data['batch']}-{data['part']}-02.jpg")

        
        shutil.move(
            os.path.join(IMAGE_DIR, "1.jpg"),
            new_img1
        )
        shutil.move(
            os.path.join(IMAGE_DIR, "2.jpg"),
            new_img2
        )

        return JsonResponse({"gear_status": gear_status})



"""   Get Image From Db to screen """

def get_image(request):
    batch_no = request.GET.get("b_number")
    part_no = request.GET.get("p_number")

    obj = MpiInspection.objects.filter(
        batch_code=batch_no,
        part_code=part_no,
        status="OK"
    ).first()
    print(obj)
    if not obj or not obj.image:
        return JsonResponse({
            "status": False,
            "message": "Not Checking Mpi Inspection"
        })

    img_array = np.frombuffer(obj.image, dtype=np.uint8)
    frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

    success, buffer = cv2.imencode(".jpg", frame)

    if not success:
        return JsonResponse({
            "status": False,
            "message": "Image encode failed"
        })

    image_url = base64.b64encode(buffer).decode("utf-8")

    return JsonResponse({
        "status": True,
        "image_base64": image_url
    })


