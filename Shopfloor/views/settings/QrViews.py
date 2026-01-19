"""Views for managing QR code-related functionalities in the Shopfloor app."""

import os

import qrcode
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.files import File
from django.http import JsonResponse
from django.shortcuts import render

from Accounts.models import Operator

from ...services.getEmployeeData import (
    get_employee_details,
    handle_department,
    handle_employee,
    handle_plant,
)


@login_required(login_url="signin")
def QrcodePage(request):
    """Render the Operator QR code page with a list of all operators."""

    operatorList = Operator.objects.all()
    return render(
        request,
        "pages/OperatorQrcode.html",
        context={"name": "QrcodePage", "operatorList": operatorList},
    )


def MakeQrCode(request):
    """Generate a QR code for an operator and return the image URL and employee name."""

    if request.method != "POST":
        return JsonResponse({"error": "Invalid request method."}, status=405)

    operator_code = request.POST.get("qr_data")
    if not operator_code:
        return JsonResponse({"error": "QR data is required."}, status=400)

    employee_data = get_employee_details(operator_code)
    if not employee_data:
        return JsonResponse(
            {
                "error": (
                    "Employee details not found. " "Please enter correct employee code."
                )
            },
            status=404,
        )

    # Extract employee details
    emp_info = {
        "name": employee_data.get("employeename"),
        "plant_code": employee_data.get("location_code"),
        "plant_name": employee_data.get("locationname"),
        "department_code": employee_data.get("department_code"),
        "department_name": employee_data.get("departmentname"),
    }

    emp_plant = handle_plant(emp_info["plant_code"], emp_info["plant_name"])
    emp_department = handle_department(
        emp_info["department_code"], emp_info["department_name"]
    )
    if not emp_plant or not emp_department:
        return JsonResponse({"error": "Invalid plant or department data."}, status=400)

    operator = handle_employee(
        operator_code, emp_info["name"], emp_plant, emp_department
    )

    # Create QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(operator_code)
    qr.make(fit=True)
    img = qr.make_image(fill="black", back_color="white")

    qr_image_name = f"{operator_code}.png"
    qr_code_dir = os.path.join(settings.MEDIA_ROOT, "qrcodes")
    if not os.path.exists(qr_code_dir):
        os.makedirs(qr_code_dir)
    media_path = os.path.join(qr_code_dir, qr_image_name)

    img.save(media_path)

    with open(media_path, "rb") as img_file:
        operator.qr_image.save(qr_image_name, File(img_file))
    operator.save()

    img_url = f"{settings.MEDIA_URL}qrcodes/{qr_image_name}"

    return JsonResponse(
        {
            "success": "QR code generated.",
            "img_url": img_url,
            "employee_name": emp_info["name"],
        }
    )
