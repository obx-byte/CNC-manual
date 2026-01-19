"""Views for managing RS232-connected devices and file transfers in Shopfloor settings."""

import json
import os
import platform
import stat
import subprocess
from concurrent.futures import ThreadPoolExecutor

import paramiko
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from Accounts.models import Employee
from Shopfloor.models.ExtraModels import BackgroundProcess, DeviceConfig
from Shopfloor.models.ProjectModels import SapPlant
from Shopfloor.utils.createLog import CreateLog


def check_device_online(device):
    """Check if a device is online by pinging its hostname."""

    # Detect if the system is Windows or Unix-based (Linux/macOS)
    is_windows = platform.system().lower() == "windows"

    # Set the ping command parameters based on the OS
    param = "-n" if is_windows else "-c"

    try:
        result = subprocess.run(
            ["ping", param, "1", device.hostname],
            capture_output=True,  # Capture output
            text=True,
            timeout=3,  # Timeout after 3 seconds
            check=False,
        )

        # Get the output and check for offline indicators
        output = result.stdout.lower()

        if "unreachable" in output or "timed out" in output or "100% loss" in output:
            device.status = "Offline"
        else:
            device.status = "Online"

    except (OSError, ValueError, subprocess.SubprocessError, subprocess.TimeoutExpired):
        device.status = "Offline"

    return device


@login_required(login_url="signin")
def DeviceList(request):
    """Render the device list page, showing all devices and their online status."""

    employee = Employee.objects.get(employee_code=request.user)
    plants = SapPlant.objects.all()

    if employee.role.role_id in ["5", "6"]:

        if employee.role.role_id in ["6"]:
            devices = list(DeviceConfig.objects.all())
        else:
            devices = DeviceConfig.objects.filter(plant__plant=employee.plant)

        with ThreadPoolExecutor(max_workers=10) as executor:
            devices = list(executor.map(check_device_online, devices))

        return render(
            request,
            "pages/rs232.html",
            {"devices": devices, "name": "devicelist", "plants": plants},
        )
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def add_device(request):
    """Handle POST request to add a new device to the system."""
    if request.method == "POST":
        plant_code = request.POST.get("SelectPlant")
        hostname = request.POST.get("hostname")
        port = request.POST.get("port")
        username = request.POST.get("username")
        password = request.POST.get("password")
        command = request.POST.get("command")

        # Check if all required fields are present
        if not all([plant_code, hostname, port, username, password, command]):
            messages.error(request, "All fields are required.")
            return redirect("devicelist")

        try:
            plant = SapPlant.objects.get(code=plant_code)
        except ObjectDoesNotExist:
            messages.error(request, f"Plant with code '{plant_code}' does not exist.")
            return redirect("devicelist")

        if DeviceConfig.objects.filter(hostname=hostname).exists():
            messages.warning(
                request, f"Device with hostname '{hostname}' already exists."
            )
            return redirect("devicelist")

        DeviceConfig.objects.create(
            plant=plant,
            hostname=hostname,
            port=port,
            username=username,
            password=password,
            command=command,
        )

        # Create the background process record
        BackgroundProcess.objects.create(client_ip=hostname)

        messages.success(request, "Device added successfully.")
        return redirect("devicelist")

    # If the method is not POST, redirect to the device list page
    return redirect("devicelist")


@login_required(login_url="signin")
def fileMover(request):
    """Render the file mover configuration page."""
    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id in ["5", "6"]:
        return render(request, "pages/fileMove.html", {"name": "fileConfig"})

    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


@require_POST
def transfer_folder(request):
    """Transfer all files from a local folder to a remote device via SFTP."""
    try:
        data = json.loads(request.body)
        ip = data.get("ip")
        username = data.get("username")
        password = data.get("password")

        source_folder = "/opt/devops/QualitySystem/documents/Development"
        destination_folder = "/home/pi/Development"

        if not os.path.isdir(source_folder):
            return JsonResponse(
                {
                    "status": "Error",
                    "message": f"Source folder '{source_folder}' does not exist on server.",
                }
            )

        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(ip, username=username, password=password)

        ssh.exec_command(f"mkdir -p {destination_folder}")

        sftp = ssh.open_sftp()

        transferred_files = []
        failed_files = []

        for file_name in os.listdir(source_folder):
            local_path = os.path.join(source_folder, file_name)
            remote_path = os.path.join(destination_folder, file_name)

            if os.path.isfile(local_path):
                try:
                    sftp.put(local_path, remote_path)
                    transferred_files.append(file_name)
                except (OSError, IOError, paramiko.SSHException) as e:
                    failed_files.append(f"{file_name}: {str(e)}")

        sftp.close()
        ssh.close()

        if failed_files:
            return JsonResponse(
                {
                    "status": "Failed",
                    "message": f"Some files failed to transfer to {ip}.",
                    "failed_files": failed_files,
                }
            )

        return JsonResponse(
            {
                "status": "Success",
                "message": f"All files transferred to {ip}.",
                "transferred_files": transferred_files,
            }
        )

    except (OSError, ValueError, paramiko.SSHException) as e:
        return JsonResponse({"status": "Error", "message": str(e)})


@require_POST
def view_remote_files(request):
    """List files and folders in a remote directory via SFTP."""
    try:
        data = json.loads(request.body)
        ip = data.get("ip")
        username = data.get("username")
        password = data.get("password")
        folder_path = data.get("folder_path", "/home/pi")
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(ip, username=username, password=password)

        sftp = ssh.open_sftp()
        entries = sftp.listdir_attr(folder_path)
        file_list = []

        for entry in entries:
            if not entry.filename.startswith("."):
                is_folder = stat.S_ISDIR(entry.st_mode)
                file_list.append({"name": entry.filename, "is_folder": is_folder})

        sftp.close()
        ssh.close()

        return JsonResponse({"files": file_list})

    except (OSError, ValueError, paramiko.SSHException) as e:
        return JsonResponse({"files": [], "error": str(e)}, status=500)
