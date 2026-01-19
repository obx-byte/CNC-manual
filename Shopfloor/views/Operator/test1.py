"""Multigauge Process Setup View"""

import json
import threading
import time
import traceback
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal

import serial
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from opcua import Client, ua
from opcua.ua.uaerrors import UaError

from Shopfloor.functions.GetShiftService import get_shift
from Shopfloor.models.ExtraModels import MultigaugeData, OPCUALogs
from Shopfloor.utils.calculate import (
    calc_diameter,
    calc_parallelism,
    calc_root_diameter,
    calc_tooth_position,
    calc_tooth_thickness,
    calc_Total_length,
)

from ...models.OperationModels import (
    Parameters,
    ProbeReading,
    ProbeRecord,
    ProbesParameters,
    ProcessFlow,
    Testmodel,
)
from ...models.WoModels import ProbeMeasurements, WorkOrderNumber
from ...utils.createLog import CreateLog

global_plc_client = None
global_plc_lock = threading.Lock()


def get_plc():
    global global_plc_client
    with global_plc_lock:
        if global_plc_client is None:
            global_plc_client = Client("opc.tcp://192.168.0.1:4840")
            global_plc_client.connect()
        return global_plc_client


def set_plc_bit(node_id, value=True):
    try:
        client = get_plc_client()
        node = client.get_node(node_id)

        # Your requested DataValue(Variant) write
        dv = ua.DataValue(ua.Variant(value, ua.VariantType.Boolean))
        node.set_value(dv)

        print(f"✔ PLC WRITE SUCCESS → {node_id} = {value}")

    except ua.UaStatusCodeError as e:
        # OPC-UA server write error
        print(f"❌ PLC WRITE FAILED → {node_id} = {value}")
        print(f"❌ OPC-UA STATUS ERROR: {e.status_code.name} - {e.status_code.doc}")

    except ua.UaError as e:
        # General OPC UA error
        print(f"❌ PLC WRITE FAILED (UaError) → {node_id}")
        print("❌ Error:", e)

    except Exception as e:
        # Any other Python-level error
        print(f"❌ PLC WRITE FAILED (Exception) → {node_id}")
        print("❌ Error:", e)


@csrf_exempt
def get_component_number(request):
    """Get Component Number"""

    workorder_id = request.GET.get("workorder_id")

    if not workorder_id:
        return JsonResponse({"success": False, "message": "Missing workorder_id"})
    try:
        WorkOrderNumber.objects.get(id=workorder_id)

        import socket

        HOST = "192.168.0.10"
        PORT = 5000

        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect((HOST, PORT))

        print("Connected")

        msg = "0A"
        client.sendall(msg.encode())
        print("Sent:", msg.strip())

        data = client.recv(1024).decode()
        print("Received:", data)

        client.close()

        if data.endswith(";OK;"):
            component = data.replace(";OK;", "")
            set_plc_bit("ns=4;i=37", True)

            return JsonResponse(
                {
                    "success": True,
                    "component_number": component,
                }
            )

        if data.endswith(";NG;") and data != ";NG;":
            component = data.replace(";NG;", "")
            return JsonResponse(
                {
                    "success": False,
                    "type": "wrong_position",
                    "component_number": component,
                }
            )

        if data == ";NG;":
            return JsonResponse({"success": False, "type": "empty"})

        return JsonResponse({"success": False, "type": "invalid", "raw": data})

    except WorkOrderNumber.DoesNotExist:
        return JsonResponse({"success": False, "message": "Work order not found"})


def MGProcessSetup(request):
    """Scan process QR and return Multigauge parameters with latest probe values."""
    if request.method != "POST":
        CreateLog(request, 2, "Invalid request method for scanning process QR.")
        return JsonResponse({"success": False, "message": "Invalid request method."})

    process_qr_value = request.POST.get("qr_code_value")
    work_order_id = request.POST.get("workorder_id")

    try:
        process_flow = ProcessFlow.objects.get(id=process_qr_value)
    except ProcessFlow.DoesNotExist:
        CreateLog(request, 2, f"Invalid QR code: {process_qr_value}")
        return JsonResponse({"success": False, "message": "Invalid QR code."})

    try:
        WorkOrderNumber.objects.get(id=work_order_id)
    except WorkOrderNumber.DoesNotExist:
        CreateLog(request, 2, f"Work order not found: {work_order_id}")
        return JsonResponse(
            {"success": False, "message": "Work order not found."}, status=404
        )

    parameters = Parameters.objects.filter(
        processflow=process_flow, inspection_type="Multigauge"
    ).order_by("created_at")

    parameter_list = []
    for param in parameters:

        if param.mglabels == "1":
            labels = ["Value"]
        elif param.mglabels == "2":
            labels = ["Min", "Max"]
        else:
            labels = ["Value"]  # default fallback

        latest_record = (
            ProbeRecord.objects.filter(parameter=param).order_by("-created_at").first()
        )

        min_values = latest_record.min_values if latest_record else []
        max_values = latest_record.max_values if latest_record else []

        parameter_list.append(
            {
                "parameter_id": str(param.id),
                "parameter_name": param.parameter_name,
                "inspection_type": param.inspection_type,
                "method_of_inspection": param.method_of_inspection,
                "labels": labels,
                "specification": param.specification,
                "minProbeVal": param.minProbeVal,
                "maxProbeVal": param.maxProbeVal,
                "latest_min_values": min_values,
                "latest_max_values": max_values,
            }
        )

    return JsonResponse({"success": True, "parameters": parameter_list})


def get_probe_values(request):
    """Return latest *fresh* probe readings only."""
    workorder_id = request.GET.get("workorder_id")
    if not workorder_id:
        return JsonResponse({"error": "Missing workorder_id"}, status=400)

    try:
        workorder = WorkOrderNumber.objects.get(id=workorder_id)
    except WorkOrderNumber.DoesNotExist:
        return JsonResponse({"error": "Invalid workorder_id"}, status=404)

    part = workorder.part

    # ----------------------------------------------------------------------
    # ✔ FIX: Only fetch readings from the last 1 second (fresh cycle data)
    # ----------------------------------------------------------------------
    max_age = timezone.now() - timedelta(seconds=5)

    latest_rs232 = (
        ProbeReading.objects.filter(
            rs232data__isnull=False, timestamp__gte=max_age, workorder_id=workorder_id
        )
        .order_by("-timestamp")
        .first()
    )

    latest_parsed = (
        ProbeReading.objects.filter(
            parsed_data__isnull=False, timestamp__gte=max_age, workorder_id=workorder_id
        )
        .order_by("-timestamp")
        .first()
    )

    # If either RS232 or PARSED is missing → no component → return nothing
    if not latest_rs232 or not latest_parsed:
        return JsonResponse([], safe=False)

    latest_data = {
        "rs232data": latest_rs232.rs232data,
        "parsed_data": latest_parsed.parsed_data,
    }

    master = getattr(Testmodel.objects.order_by("-created_at").first(), "value", None)
    master1 = getattr(
        Testmodel.objects.order_by("-created_at").first(), "rs232_data", None
    )

    rs232_value = latest_data["rs232data"].get("value")
    present = latest_data["parsed_data"]

    CALCULATION_MAP = {
        "Total length": calc_Total_length,
        "Parallelism": calc_parallelism,
        "Diameter id": calc_diameter,
        "Tooth positioning": calc_tooth_position,
        "Tooth thickness": calc_tooth_thickness,
        "Root diameter": calc_root_diameter,
    }

    flexible_rules = {
        "Diameter id": ["Value"],
        "Total length": ["Min", "Max"],
        "Parallelism": ["Value"],
        "Tooth positioning": ["Value"],
        "Tooth thickness": ["Value"],
        "Root diameter": ["Value"],
    }

    parameters = Parameters.objects.filter(processflow__part=part).order_by(
        "created_at"
    )

    result_list = []

    for idx, p in enumerate(parameters):
        param_name = p.parameter_name
        calc_func = CALCULATION_MAP.get(param_name)
        if not calc_func:
            continue

        teach_min = p.teach_min

        try:
            if idx == 0:
                values = calc_func(master1, rs232_value, teach_min)
            else:
                values = calc_func(master, present, teach_min)

            if values is None:
                values = [0] * len(flexible_rules.get(param_name, ["Value"]))
            elif not isinstance(values, (list, tuple)):
                values = [values]
        except:
            values = [0] * len(flexible_rules.get(param_name, ["Value"]))

        result_list.append(
            {
                "parameter_name": param_name,
                "labels": flexible_rules.get(param_name, ["Value"]),
                "values": values,
            }
        )

    # ----------------------------------------------------------------------
    # ✔ Return ONLY if all values > 0 (valid measurement)
    # ----------------------------------------------------------------------
    def all_values_ready(data):
        for item in data:
            for v in item.get("values", []):
                try:
                    if float(v) <= 0:
                        return False
                except:
                    return False
        return True

    if all_values_ready(result_list):
        return JsonResponse(result_list, safe=False)

    return JsonResponse([], safe=False)


@csrf_exempt
@require_POST
def save_probe_value(request):
    try:
        data = json.loads(request.body)
        workorder_id = data.get("workorder_id")
        employee_code = data.get("employee_code")
        cycleComplete = data.get("cycleComplete")
        params = data.get("parameters", [])

        componentNumber = data.get("componentNumber")

        workorder = get_object_or_404(WorkOrderNumber, id=workorder_id)
        dt = timezone.now().astimezone()
        shift = get_shift(dt.timestamp())

        any_not_ok = any(p["status"].lower() != "ok" for p in params)
        status = "Not OK" if any_not_ok else "OK"

        for p in params:
            parameter = get_object_or_404(Parameters, id=p["parameter_id"])
            value = Decimal(p["value"])
            ProbeMeasurements.objects.create(
                work_order=workorder,
                operator=employee_code,
                cycleComplete=cycleComplete,
                component_number=componentNumber,
                date=dt.date(),
                time=dt.time(),
                status=p["status"],
                shift=shift,
                value=value,
                parameter=parameter,
            )

        return JsonResponse({"success": True, "message": f"Batch saved ({status})"})

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)})


import threading


def get_plc_client():
    global global_plc_client

    with global_plc_lock:
        if global_plc_client is None:
            global_plc_client = Client("opc.tcp://192.168.0.1:4840")

        try:
            global_plc_client.get_node("ns=4;i=4").get_value()
            return global_plc_client
        except:
            try:
                global_plc_client.disconnect()
            except:
                pass

            global_plc_client = Client("opc.tcp://192.168.0.1:4840")
            global_plc_client.connect()
            return global_plc_client


@csrf_exempt
@require_POST
def saveToPlc(request):
    try:
        data = json.loads(request.body)
        params = data.get("parameters", [])

        any_not_ok = any(p["status"].lower() != "ok" for p in params)
        status = "Not OK" if any_not_ok else "OK"

        node_id = "ns=4;i=7" if any_not_ok else "ns=4;i=6"

        client = get_plc_client()
        plc_node = client.get_node(node_id)

        plc_node.set_value(ua.DataValue(ua.Variant(True, ua.VariantType.Boolean)))

        return JsonResponse({"success": True, "status": status})

    except Exception as e:
        print("⚠️ OPC-UA write error:", e)
        return JsonResponse({"success": False, "error": str(e)}, status=500)


@csrf_exempt
def get_latest_fault(request):
    client_ip = request.GET.get("ip")
    if not client_ip:
        return JsonResponse({"status": "error", "message": "Missing IP"}, status=400)

    latest_fault = (
        OPCUALogs.objects.filter(ip_address=client_ip, cleared=False)
        .order_by("-timestamp")
        .values("description", "timestamp")
        .first()
    )

    if latest_fault:
        return JsonResponse(
            {
                "status": "success",
                "fault": latest_fault["description"],
                "timestamp": latest_fault["timestamp"],
            }
        )
    else:
        return JsonResponse({"status": "success", "fault": None})


# def check_opcua_status(request):

#     node_id = "ns=4;i=20"

#     try:
#         client = get_opcua_client()
#         plc_node = client.get_node(node_id)
#         plc_value = plc_node.get_value()

#         return JsonResponse({"clear": plc_value})

#     except Exception as e:
#         return JsonResponse({"error": str(e), "clear": False}, status=200)


# def get_opcua_client():

#     global opcua_client
#     import threading

#     opcua_client = None
#     opcua_lock = threading.Lock()
#     opcua_url = "opc.tcp://192.168.0.1:4840"

#     with opcua_lock:
#         # If client not created, create it
#         if opcua_client is None:
#             opcua_client = Client(opcua_url)

#         # Try reconnect if not connected
#         try:
#             opcua_client.connect()
#         except:
#             try:
#                 opcua_client.disconnect()
#             except:
#                 pass
#             opcua_client = Client(opcua_url)
#             opcua_client.connect()

#         return opcua_client
