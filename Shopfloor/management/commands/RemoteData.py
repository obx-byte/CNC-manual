import requests
from django.core.management.base import BaseCommand

from ...models.ExtraModels import BackgroundProcess, DeviceConfig, SSHLog


class Command(BaseCommand):
    """Start or stop remote serial reader via HTTP (no SSH)."""

    help = "Trigger remote agent to start or stop serial reading"

    def add_arguments(self, parser):
        parser.add_argument("ip", type=str, help="Device IP")
        parser.add_argument(
            "--action", type=str, choices=["start", "stop"], default="start"
        )

    def handle(self, *args, **options):
        ip = options["ip"]
        action = options["action"]

        try:
            device = DeviceConfig.objects.get(hostname=ip)
        except DeviceConfig.DoesNotExist:
            self.stderr.write(self.style.ERROR(f"No device found for IP {ip}."))
            return

        instance = BackgroundProcess.objects.get(client_ip=ip)

        if action == "start" and instance.is_running:
            self.stdout.write(self.style.WARNING(f"Already running on {ip}."))
            return
        if action == "stop" and not instance.is_running:
            self.stdout.write(self.style.WARNING(f"No running process on {ip}."))
            return

        url = f"http://{device.hostname}:9090/{action}"

        try:
            response = requests.post(url, timeout=10)
            result = response.json()
            SSHLog.objects.create(
                hostname=device.hostname, command=action, stdout=str(result)
            )
            self.stdout.write(
                self.style.SUCCESS(f"{action.capitalize()} OK on {ip}: {result}")
            )
        except Exception as e:
            SSHLog.objects.create(
                hostname=device.hostname, command=action, stderr=str(e)
            )
            self.stderr.write(self.style.ERROR(str(e)))

        instance.is_running = action == "start"
        instance.force_stop = action == "stop"
        instance.save()
