# pylint: disable=R0915
"""Django management command for remote SSH execution."""

import socket
import time
import traceback

import paramiko
from django.core.management.base import BaseCommand

from ...models.ExtraModels import BackgroundProcess, DeviceConfig, SSHLog


class Command(BaseCommand):
    """Management command to run remote SSH command."""

    help = "Run a remote command via SSH for a specific device."

    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument("ip", type=str, help="Device IP address")

    def execute_command(self, device, ip):
        """Execute remote command via SSH."""
        self.stdout.write(self.style.SUCCESS(f"Processing device: {device.hostname}"))

        try:
            instance = BackgroundProcess.objects.get(client_ip=ip)

            instance.refresh_from_db()
            if instance.is_running:
                msg = f"Process is already running for {device.hostname}."
                self.stdout.write(self.style.WARNING(msg))
                return

            instance.is_running = True
            instance.save()

            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            try:
                self.stdout.write(
                    self.style.SUCCESS(f"Connecting to {device.hostname}...")
                )
                ssh.connect(
                    hostname=device.hostname,
                    port=device.port,
                    username=device.username,
                    password=device.password,
                    timeout=10,
                )

                msg = "connected to ssh"

                SSHLog.objects.create(
                    hostname=device.hostname,
                    command="N/A",
                    stdout=msg,
                )
            except paramiko.AuthenticationException:
                msg = f"Authentication failed for {device.hostname}."
                self.stderr.write(self.style.ERROR(msg))
                SSHLog.objects.create(
                    hostname=device.hostname,
                    command="Authentication attempt",
                    stderr=msg,
                )
                return
            except paramiko.SSHException as e:
                msg = f"SSH error on {device.hostname}: {str(e)}"
                self.stderr.write(self.style.ERROR(msg))
                SSHLog.objects.create(
                    hostname=device.hostname, command="N/A", stderr=msg
                )
                return
            except socket.timeout:
                msg = f"Timeout connecting to {device.hostname}."
                self.stderr.write(self.style.ERROR(msg))
                SSHLog.objects.create(
                    hostname=device.hostname, command="N/A", stderr=msg
                )
                return
            except:
                msg = (
                    f"Failed to connect to {device.hostname}: {traceback.format_exc()}"
                )
                self.stderr.write(self.style.ERROR(msg))
                SSHLog.objects.create(
                    hostname=device.hostname, command="N/A", stderr=msg
                )
                return

            transport = ssh.get_transport()
            channel = transport.open_session()

            primary_cmd = "/usr/bin/python -u /home/pi/Development/serial1_adv.py"
            fallback_cmd = "/usr/bin/python -u /home/cizeron/Development/serial1_adv.py"

            stdin, stdout, stderr = ssh.exec_command(
                "test -f /home/pi/Development/serial1_adv.py && echo OK || echo FAIL"
            )
            result = stdout.read().decode().strip()

            if result == "OK":
                command = primary_cmd
            else:
                command = fallback_cmd

            channel.exec_command(command)

            self.stdout.write(
                self.style.SUCCESS(f"Command started via SSH on {device.hostname}.")
            )

            output_data = ""
            error_data = ""

            while True:
                if channel.recv_ready():
                    output = channel.recv(1024).decode("utf-8")
                    self.stdout.write(output)
                    output_data += output

                    if "Retrying in" not in output_data:
                        SSHLog.objects.create(
                            hostname=device.hostname,
                            command=command,
                            stdout=output_data if output_data else None,
                            stderr=error_data if error_data else None,
                        )

                if channel.exit_status_ready():
                    break

                instance.refresh_from_db()
                if instance.force_stop:
                    self.stdout.write(
                        self.style.WARNING("Force stop detected. Stopping process.")
                    )
                    channel.close()
                    break

                time.sleep(2)

            if not channel.closed:
                exit_status = channel.recv_exit_status()
                self.stdout.write(
                    self.style.SUCCESS(f"Command exited with status {exit_status}")
                )

            ssh.close()

        except:
            error_msg = (
                f"An error occurred on {device.hostname}: {traceback.format_exc()}"
            )
            self.stderr.write(error_msg)
            SSHLog.objects.create(
                hostname=device.hostname, command="N/A", stderr=error_msg
            )

        finally:
            instance.is_running = False
            instance.save()
            self.stdout.write(
                self.style.SUCCESS(f"Process status reset for {device.hostname}.")
            )

    def handle(self, *args, **options):
        """Handle command execution."""
        ip = options["ip"]
        print(ip)

        try:
            device = DeviceConfig.objects.get(hostname=ip)
        except DeviceConfig.DoesNotExist:
            self.stdout.write(self.style.ERROR(f"No device found with IP {ip}."))
            return

        instance = BackgroundProcess.objects.get(client_ip=ip)

        if instance.force_stop:
            self.stdout.write(
                self.style.WARNING("Force stop is enabled. Aborting execution.")
            )
            return

        self.stdout.write(
            self.style.SUCCESS(f"Starting SSH execution on device {ip}...")
        )

        self.execute_command(device, ip)

        self.stdout.write(self.style.SUCCESS(f"Execution completed for device {ip}."))
