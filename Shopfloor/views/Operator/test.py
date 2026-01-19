import re
import threading
import time

import serial
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from opcua import Client

from Shopfloor.models.ExtraModels import OPCUALogs
from Shopfloor.models.OperationModels import ProbeReading
from Shopfloor.models.WoModels import WorkOrderNumber

capture_threads = {}  # { ip: Thread }
capture_flags = {}  # { ip: bool }  -> whether capture is enabled for this IP
latest_clear_flag = None  # last value of OPC clear node
capture_lock = threading.Lock()


# 🔹 NEW: shared buffer to pair RS232 + RS485 data per IP
combined_data = (
    {}
)  # { ip: { "rs232": None, "rs232_raw": None, "rs485": None, "rs485_raw": None } }
combined_lock = threading.Lock()


def get_client_ip(request):
    """Return the real client IP address (works behind reverse proxies)."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0].strip()
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip


def extract_actual_value(data):
    """
    Extract 3rd float value from *...# frame.

    Protocol assumption (as in your original code):
    - Frame starts with '*', ends with '#'
    - Contains multiple values like 123.4567
    - You want the 3rd such value
    - Then you trim first and last character from that value
    """
    try:
        cleaned = data.strip("*#A")
        chunks = re.findall(r"\d{3}\.\d{4}", cleaned)
        if len(chunks) >= 3:
            actual_val = chunks[2]
            trimmed = actual_val[1:-1]
            return trimmed
    except Exception:
        pass
    return None


def parse_f_frame(line):
    """
    Parse F-type RS232 data.

    Looks for tokens like F01012345, F02012345 etc.
    Collects F01..F07 and returns a list [F01, F02, ..., F07] once all 7 are present.
    """
    clean = re.sub(r"[^\x20-\x7E,]", "", line)
    tokens = re.findall(r"F\d{7,8}", clean)

    frame_dict = {}
    for t in tokens:
        channel = t[1:3]
        value_str = t[3:]
        if channel.isdigit() and 1 <= int(channel) <= 7:
            try:
                value = int(value_str)
            except ValueError:
                continue
            frame_dict[f"F0{int(channel)}"] = value
        if len(frame_dict) == 7:
            break

    if len(frame_dict) == 7:
        return [frame_dict[f"F0{i}"] for i in range(1, 8)]
    return None


# ------------------------------------------------------------------------------
# SERIAL READER (USB0 & USB1)
# ------------------------------------------------------------------------------
def serial_reader(
    name, ser, client_ip, work_order_id, employee_code, buffer_ref, stop_event
):
    """
    Continuously read data from serial port while:
    - capture_flags[client_ip] is True AND
    - stop_event is not set.

    Handles:
    - F-type frames (treated as RS485 / parsed_data)
    - *...# frames (treated as RS232 / rs232data)
    """
    try:
        is_usb1 = str(ser.baudrate) == "9600"
        buffer = buffer_ref.get(name, "")

        while not stop_event.is_set() and capture_flags.get(client_ip, False):

            # Auto trigger only for USB1 (9600 baud)
            if is_usb1:
                ser.write(b"\r\n")
                ser.flush()
                time.sleep(0.2)  # wait for device to respond

            # Read available data
            try:
                if ser.in_waiting > 0:
                    data = ser.read(ser.in_waiting).decode(errors="ignore")
                    if data:
                        buffer += data
                        buffer_ref[name] = buffer
                else:
                    time.sleep(0.01)
            except Exception as e:
                ProbeReading.objects.create(
                    ip_address=client_ip,
                    raw_data=f"{name} read error: {e}",
                    status="error",
                )
                break

            # ----------------- HANDLE F-FRAMES (RS485 / parsed_data) -----------------
            if "F" in buffer:
                parsed = parse_f_frame(buffer)
                if parsed:
                    # 🔹 NEW: store RS485 in shared combined buffer instead of saving alone
                    with combined_lock:
                        packet = combined_data.setdefault(
                            client_ip,
                            {
                                "rs232": None,
                                "rs232_raw": None,
                                "rs485": None,
                                "rs485_raw": None,
                            },
                        )
                        packet["rs485"] = parsed
                        packet["rs485_raw"] = buffer.strip()

                        # if RS232 already arrived → save combined record
                        if packet["rs232"] is not None and packet["rs485"] is not None:
                            ProbeReading.objects.create(
                                ip_address=client_ip,
                                employee_code=employee_code,
                                workorder_id=work_order_id,
                                raw_data=f"RS232: {packet['rs232_raw']} | RS485: {packet['rs485_raw']}",
                                rs232data=packet["rs232"],
                                parsed_data=packet["rs485"],
                                status="success",
                            )
                            # reset for next cycle
                            packet["rs232"] = None
                            packet["rs232_raw"] = None
                            packet["rs485"] = None
                            packet["rs485_raw"] = None

                    buffer = ""
                    buffer_ref[name] = buffer
                    # continue main loop

            # ----------------- HANDLE *...# FRAMES (RS232 / rs232data) -----------------
            while "#" in buffer:
                idx = buffer.find("#")
                frame = buffer[: idx + 1]
                val = extract_actual_value(frame)
                if val is not None:
                    # 🔹 NEW: store RS232 in shared combined buffer instead of saving alone
                    with combined_lock:
                        packet = combined_data.setdefault(
                            client_ip,
                            {
                                "rs232": None,
                                "rs232_raw": None,
                                "rs485": None,
                                "rs485_raw": None,
                            },
                        )
                        packet["rs232"] = {"value": val}
                        packet["rs232_raw"] = frame.strip()

                        # if RS485 already arrived → save combined record
                        if packet["rs232"] is not None and packet["rs485"] is not None:
                            ProbeReading.objects.create(
                                ip_address=client_ip,
                                employee_code=employee_code,
                                workorder_id=work_order_id,
                                raw_data=f"RS232: {packet['rs232_raw']} | RS485: {packet['rs485_raw']}",
                                rs232data=packet["rs232"],
                                parsed_data=packet["rs485"],
                                status="success",
                            )
                            # reset for next cycle
                            packet["rs232"] = None
                            packet["rs232_raw"] = None
                            packet["rs485"] = None
                            packet["rs485_raw"] = None

                buffer = buffer[idx + 1 :]
                buffer_ref[name] = buffer

            # ----------------- PREVENT BUFFER OVERFLOW -----------------
            if len(buffer) > 5000:
                buffer = buffer[-1000:]
                buffer_ref[name] = buffer

            time.sleep(0.05)

    except Exception as e:
        ProbeReading.objects.create(
            ip_address=client_ip, raw_data=str(e), status="error"
        )

    finally:
        try:
            ser.close()
        except Exception:
            pass


# ------------------------------------------------------------------------------
# MAIN CONTINUOUS PLC + OPC UA LOOP
# ------------------------------------------------------------------------------
def continuous_capture_loop(client_ip, work_order_id=None, employee_code=None):
    """
    Main loop that:
    - Monitors OPC UA alarm tags (including emergency stop).
    - Handles PLC STOP / CAPTURE signals.
    - Starts/stops serial readers for /dev/ttyUSB0 and /dev/ttyUSB1.
    """
    global capture_flags, latest_clear_flag

    opcua_url = "opc.tcp://192.168.0.1:4840"

    # -------------------------------------------------
    # ALL OPC TAGS YOU WANT TO MONITOR CONTINUOUSLY
    # -------------------------------------------------
    MONITORED_TAGS = {
        "airpressure-low": {
            "node_id": "ns=4;i=11",
            "description": "Air pressure low detected",
        },
        "airpressure-high": {
            "node_id": "ns=4;i=12",
            "description": "Air pressure high detected",
        },
        "component-miss": {
            "node_id": "ns=4;i=14",
            "description": "Component Present sensor missed",
        },
        "cyl1-upswitch": {
            "node_id": "ns=4;i=15",
            "description": "Cylinder 1 upread switch miss",
        },
        "cyl1-downswitch": {
            "node_id": "ns=4;i=16",
            "description": "Cylinder 1 down read switch miss",
        },
        "cyl2-fwdswitch": {
            "node_id": "ns=4;i=17",
            "description": "Cylinder 2 forward read switch miss",
        },
        "cyl2-revswitch": {
            "node_id": "ns=4;i=18",
            "description": "Cylinder 2 reverse read switch miss",
        },
        "emergency-stop": {
            "node_id": "ns=4;i=19",
            "description": "Emergency stop activated",
        },
    }

    tag_nodes = {}
    tag_active = {name: False for name in MONITORED_TAGS.keys()}

    def log(msg):
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [{client_ip}] {msg}")

    client = None
    capture_node = None
    stop_node = None
    clear_node = None

    plc_state = "WAIT_STOP_RELEASE"

    # serial threads for this loop
    serial_threads = []
    serial_stop_event = None  # threading.Event shared by all serial readers
    buffer_ref = {}
    last_heartbeat = time.time()

    # -------------------------------------------------
    # INIT TAG NODES
    # -------------------------------------------------
    def init_tag_nodes():
        tag_nodes.clear()
        for tag_name, tag_info in MONITORED_TAGS.items():
            tag_nodes[tag_name] = client.get_node(tag_info["node_id"])
        log("🔁 OPC UA tag nodes initialized")

    # -------------------------------------------------
    # ENSURE OPC CONNECTION
    # -------------------------------------------------
    def ensure_connected():
        nonlocal client, capture_node, stop_node, clear_node
        try:
            # simple heartbeat read
            capture_node.get_value()
            return True
        except Exception:
            log("⚠️ OPC UA disconnected → reconnecting...")
            try:
                client.disconnect()
            except Exception:
                pass
            time.sleep(1)
            try:
                client = Client(opcua_url)
                client.connect()
                capture_node = client.get_node("ns=4;i=4")
                stop_node = client.get_node("ns=4;i=5")
                clear_node = client.get_node("ns=4;i=20")
                init_tag_nodes()
                log("✅ OPC UA reconnected")
                return True
            except Exception as e:
                log(f"❌ Reconnect failed: {e}")
                time.sleep(2)
                return False

    # -------------------------------------------------
    # LOG TAG TRANSITIONS
    # -------------------------------------------------
    def update_tag_log(tag_name, description, now_active):
        """Write activation/clear in OPCUALogs."""
        if now_active:  # ACTIVATED
            exists = OPCUALogs.objects.filter(
                ip_address=client_ip,
                description=description,
                cleared=False,
            ).last()
            if not exists:
                OPCUALogs.objects.create(
                    ip_address=client_ip,
                    description=description,
                    timestamp=timezone.now(),
                )
            log(f"🚨 {description}")
        else:  # CLEARED
            OPCUALogs.objects.filter(
                ip_address=client_ip,
                description=description,
                cleared=False,
            ).update(cleared=True, cleared_at=timezone.now())
            log(f"✅ {description} cleared")

    # -------------------------------------------------
    # MONITOR ALL TAGS (RUN EVERY LOOP)
    # -------------------------------------------------
    def monitor_all_tags():
        """Returns emergency_active True/False."""
        emergency_active = False

        for tag_name, tag_info in MONITORED_TAGS.items():
            description = tag_info["description"]
            try:
                node = tag_nodes[tag_name]
                v = bool(node.get_value())

                # emergency-stop → debounce double read
                if tag_name == "emergency-stop":
                    time.sleep(0.02)
                    v = v or bool(node.get_value())

                # handle activation/clear
                if v != tag_active[tag_name]:
                    tag_active[tag_name] = v
                    update_tag_log(tag_name, description, v)

                if tag_name == "emergency-stop" and v:
                    emergency_active = True

            except Exception as e:
                log(f"⚠️ Tag read failed for {tag_name}: {e}")
                ensure_connected()

        return emergency_active

    # -------------------------------------------------
    # SAFE RS232 THREAD WRAPPER
    # -------------------------------------------------
    def safe_serial_reader(*args):
        try:
            serial_reader(*args)
        except Exception as e:
            ProbeReading.objects.create(
                ip_address=client_ip,
                raw_data=f"Serial thread error: {e}",
                status="error",
            )
            log(f"💥 Serial crashed: {e}")

    # -------------------------------------------------
    # STOP ALL SERIAL THREADS
    # -------------------------------------------------
    def stop_all_serial_threads():
        nonlocal serial_threads, serial_stop_event
        if serial_stop_event is not None:
            serial_stop_event.set()
        for t in serial_threads:
            try:
                t.join(timeout=1)
            except Exception:
                pass
        serial_threads = []
        serial_stop_event = None
        log("🧹 All serial threads stopped")

    # -------------------------------------------------
    # MAIN LOOP
    # -------------------------------------------------
    try:
        log("🔄 Capture service started")

        client = Client(opcua_url)
        client.connect()

        capture_node = client.get_node("ns=4;i=4")
        stop_node = client.get_node("ns=4;i=5")
        clear_node = client.get_node("ns=4;i=20")

        init_tag_nodes()

        with capture_lock:
            capture_flags[client_ip] = True

        plc_state = "WAIT_STOP_RELEASE"

        while capture_flags.get(client_ip, False):

            # --- Read clear-input signal ---
            try:
                latest_clear_flag = bool(clear_node.get_value())
            except Exception:
                latest_clear_flag = False

            # --- Monitor all tags (every 100ms) ---
            emergency_active = monitor_all_tags()

            # -------------------------------------------------
            # EMERGENCY STOP HANDLING WITH AUTO RESTART
            # -------------------------------------------------
            if emergency_active:
                log("🛑 Emergency active → Pausing capture")
                # DO NOT set capture_flags to False here
                # Just stop serial threads and wait for clear
                stop_all_serial_threads()

                # wait until emergency clears or capture is stopped
                while capture_flags.get(client_ip, False):
                    time.sleep(0.1)
                    emergency_active = monitor_all_tags()
                    if not emergency_active:
                        log("✅ Emergency cleared → Auto resume capture")
                        break
                    ensure_connected()

                plc_state = "WAIT_STOP_RELEASE"
                continue  # jump to top of loop

            # -------------------------------------------------
            # OPC CONNECTION HEARTBEAT
            # -------------------------------------------------
            if time.time() - last_heartbeat > 30:
                ensure_connected()
                last_heartbeat = time.time()

            # -------------------------------------------------
            # READ PLC NODES
            # -------------------------------------------------
            try:
                plc_capture = bool(capture_node.get_value())
                plc_stop = bool(stop_node.get_value())
            except Exception:
                ensure_connected()
                time.sleep(0.1)
                continue

            # -------------------------------------------------
            # PLC STATE MACHINE
            # -------------------------------------------------
            if plc_state == "WAIT_STOP_RELEASE":
                if not plc_stop:
                    log("ℹ️ STOP released → waiting for trigger")
                    plc_state = "WAIT_TRIGGER"

            elif plc_state == "WAIT_TRIGGER":
                if plc_capture:
                    log("▶️ PLC Trigger → Starting serial threads")

                    buffer_ref = {}
                    stop_all_serial_threads()
                    serial_stop_event = threading.Event()
                    serial_threads = []

                    serial_ports = [
                        {
                            "port": "/dev/ttyUSB0",
                            "baudrate": 115200,
                            "name": "Main RS232",
                        },
                        {
                            "port": "/dev/ttyUSB1",
                            "baudrate": 9600,
                            "name": "Secondary RS232",
                        },
                    ]

                    for sp in serial_ports:
                        try:
                            ser = serial.Serial(
                                sp["port"], baudrate=sp["baudrate"], timeout=0
                            )
                            buffer_ref[sp["name"]] = ""
                            t = threading.Thread(
                                target=safe_serial_reader,
                                args=(
                                    sp["name"],
                                    ser,
                                    client_ip,
                                    work_order_id,
                                    employee_code,
                                    buffer_ref,
                                    serial_stop_event,
                                ),
                                daemon=True,
                            )
                            serial_threads.append(t)
                            t.start()
                            log(f"✅ Started {sp['name']}")
                        except Exception as e:
                            ProbeReading.objects.create(
                                ip_address=client_ip,
                                raw_data=f"{sp['port']} open failed: {e}",
                                status="error",
                            )
                            log(f"❌ Failed opening {sp['name']}: {e}")

                    plc_state = "CAPTURING"

            elif plc_state == "CAPTURING":
                if plc_stop:
                    log("🛑 PLC STOP → ending capture")
                    stop_all_serial_threads()
                    ensure_connected()
                    plc_state = "WAIT_STOP_RELEASE"
                    log("⏳ Ready for next cycle")

            # --- Loop delay for 100ms frequency ---
            time.sleep(0.1)

    except Exception as e:
        ProbeReading.objects.create(
            ip_address=client_ip,
            raw_data=str(e),
            status="error",
        )
        log(f"💥 Fatal loop error: {e}")

    finally:
        with capture_lock:
            capture_flags[client_ip] = False
        stop_all_serial_threads()
        if client:
            try:
                client.disconnect()
            except Exception:
                pass
        log("🔚 Capture loop stopped")


# ------------------------------------------------------------------------------
# OUTER SERVICE (AUTO-RESTART)
# ------------------------------------------------------------------------------
def start_capture_service(client_ip, work_order_id=None, employee_code=None):
    """
    Wrapper that can auto-restart continuous_capture_loop if it crashes.
    Stops completely when capture_flags[client_ip] is set to False by stop_process().
    """
    global capture_flags

    with capture_lock:
        capture_flags[client_ip] = True

    while True:
        if not capture_flags.get(client_ip, False):
            break

        try:
            continuous_capture_loop(client_ip, work_order_id, employee_code)
        except Exception as e:
            ProbeReading.objects.create(
                ip_address=client_ip,
                raw_data=str(e),
                status="fatal",
            )
            time.sleep(3)

        if not capture_flags.get(client_ip, False):
            break


# ------------------------------------------------------------------------------
# VIEW: START MULTIGAUGE CAPTURE
# ------------------------------------------------------------------------------
def MultiGaugeUpdate(request):
    """Start multigauge capture loop for the user’s IP."""
    global capture_threads, capture_flags

    if request.method == "POST":
        work_order_id = request.POST.get("work_order_id")
        employee_code = request.POST.get("employee_code")
        client_ip = get_client_ip(request)

        print(f"📋 Start capture from IP {client_ip}, Work Order: {work_order_id}")

        try:
            workorder = WorkOrderNumber.objects.get(workOrderNumber=work_order_id)
        except WorkOrderNumber.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Work order not found"})

        with capture_lock:
            # Clear any stale thread before new start
            old_thread = capture_threads.get(client_ip)
            if old_thread and old_thread.is_alive():
                print(f"🧹 Terminating old capture thread for {client_ip}")
                capture_flags[client_ip] = False
                old_thread.join(timeout=2)

            # ✅ Start capture only if not already running
            if not capture_flags.get(client_ip, False):
                capture_flags[client_ip] = True
                t = threading.Thread(
                    target=start_capture_service,  # 🔁 Uses the restart-safe wrapper
                    args=(client_ip, work_order_id, employee_code),
                    daemon=True,
                )
                capture_threads[client_ip] = t
                t.start()
                print(f"🚀 Capture thread started for {client_ip}")
            else:
                print(f"⚠️ Capture already running for {client_ip}")

        return render(
            request,
            "Operator/multigauge/updateMultigauge.html",
            {
                "workorder": workorder,
                "workorder_id": workorder.id,
                "employee_code": employee_code,
                "client_ip": client_ip,
                "csp_nonce": request.csp_nonce,
            },
        )

    return render(request, "Operator/multigauge/updateMultigauge.html")


# ------------------------------------------------------------------------------
# API: STOP PROCESS
# ------------------------------------------------------------------------------
@csrf_exempt
def stop_process(request):
    global capture_flags, capture_threads

    user_ip = request.POST.get("user_ip") or request.GET.get("user_ip")

    if not user_ip:
        return JsonResponse(
            {"status": "error", "message": "Missing user_ip"}, status=400
        )

    with capture_lock:
        is_running = capture_flags.get(user_ip, False)
        if is_running:
            capture_flags[user_ip] = False
            t = capture_threads.get(user_ip)
        else:
            t = None

    if is_running:
        print(f"🛑 Stop signal received for IP {user_ip}")
        if t and t.is_alive():
            t.join(timeout=3)
        return JsonResponse({"status": "success", "message": "Stopped capture."})

    return JsonResponse({"status": "info", "message": "No active capture for this IP."})


# ------------------------------------------------------------------------------
# API: CHECK OPC UA CLEAR FLAG
# ------------------------------------------------------------------------------
def check_opcua_status(request):
    global latest_clear_flag
    return JsonResponse({"clear": latest_clear_flag})
