from datetime import datetime

import openpyxl
from django.contrib import messages
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import render
from openpyxl import Workbook

from Shopfloor.models.OperationModels import Parameters, ProcessFlow
from Shopfloor.models.WoModels import ParameterControlEntry, WorkOrderNumber


def calculate_status(parameter_obj, actual_val):
    try:
        val = float(actual_val)
        if parameter_obj.ucl is not None and parameter_obj.lcl is not None:
            return "OK" if parameter_obj.lcl <= val <= parameter_obj.ucl else "NOT OK"
    except Exception:
        pass
    return "Unknown"


def download_pcd_template(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "PCD Upload Template"
    ws.append(
        [
            "workOrderNumber",
            "OperationName",
            "ParameterName",
            "Frequency",
            "TearDropNo",
            "ActualValue",
            "Status",
            "VisualStatus",
            "EmployeeCode",
            "MethodOfInspection",
            "AbnormalSituation",
            "InspectionType",
            "Date",
            "Time",
            "Shift",
            "MachineNumber",
        ]
    )
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="PCD_Upload_Template.xlsx"'
    wb.save(response)
    return response


def generate_error_excel(error_rows):
    wb = Workbook()
    ws = wb.active
    ws.title = "Upload Errors"

    headers = [
        "Excel Row No",
        "Work Order",
        "Operation",
        "Parameter",
        "Error Reason",
    ]
    ws.append(headers)

    for err in error_rows:
        ws.append(
            [
                err["row"],
                err["workorder"],
                err["operation"],
                err["parameter"],
                err["error"],
            ]
        )

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="PCD_Upload_Errors.xlsx"'

    wb.save(response)
    return response


def upload_pcd_excel(request):
    if request.method != "POST":
        return render(request, "pages/file_upload.html")

    excel_file = request.FILES.get("excel_file")
    if not excel_file:
        messages.error(request, "No file uploaded")
        return render(request, "pages/file_upload.html")

    wb = openpyxl.load_workbook(excel_file)
    sheet = wb.active

    objects_to_create = []
    error_rows = []

    with transaction.atomic():
        for row_idx, row in enumerate(
            sheet.iter_rows(min_row=2, values_only=True), start=2
        ):
            if not any(row):
                continue

            try:
                (
                    workOrderNumber,
                    DateVal,
                    TimeVal,
                    Shift,
                    Frequency,
                    MachineNumber,
                    OperationName,
                    ParameterName,
                    TearDropNo,
                    ActualValue,
                    Status,
                    VisualStatus,
                    EmployeeCode,
                    MethodOfInspection,
                    AbnormalSituation,
                    InspectionType,
                ) = row

                sd = workOrderNumber

                workorder = WorkOrderNumber.objects.get(
                    workOrderNumber=str(workOrderNumber).strip()
                )

                processflow = ProcessFlow.objects.get(
                    part=workorder.part,
                    operation_name=OperationName,
                )

                parameter = Parameters.objects.get(
                    processflow=processflow,
                    parameter_name=ParameterName,
                    tear_drop_no=TearDropNo,
                )

                # Date
                if isinstance(DateVal, datetime):
                    date_obj = DateVal.date()
                else:
                    date_obj = datetime.strptime(str(DateVal), "%Y-%m-%d").date()

                # Time
                time_str = (
                    TimeVal.strftime("%I:%M %p")
                    if isinstance(TimeVal, datetime)
                    else str(TimeVal)
                )

                objects_to_create.append(
                    ParameterControlEntry(
                        workorder=workorder,
                        processflow=processflow,
                        parameter=parameter,
                        tear_drop_no=TearDropNo,
                        date=date_obj,
                        time=time_str,
                        shift=Shift,
                        status=Status,
                        actualVal=str(ActualValue),
                        actualStatus=VisualStatus,
                        employee_code=EmployeeCode,
                        method_of_inspection=MethodOfInspection,
                        frequency=int(Frequency) if Frequency else None,
                        abnormal_situation=AbnormalSituation,
                        InspectionType=InspectionType,
                        machineNumber=MachineNumber,
                        entry="Manual Upload",
                    )
                )

            except Exception as e:
                error_rows.append(
                    {
                        "row": row_idx,
                        "workorder": sd,
                        "operation": OperationName,
                        "parameter": ParameterName,
                        "error": str(e),
                    }
                )

        # ❌ If errors exist → generate error Excel
        if error_rows:
            return generate_error_excel(error_rows)

        # ✅ Insert only if NO errors
        ParameterControlEntry.objects.bulk_create(objects_to_create, batch_size=1000)

    messages.success(request, f"{len(objects_to_create)} rows uploaded successfully")
    return render(request, "pages/file_upload.html")
