import subprocess
import os
from django.core.management.base import BaseCommand
from django.conf import settings
from Shopfloor.models.ExtraModels import QmsLogs


class Command(BaseCommand):
    help = "List folders and download Excel files from SMB share"

    def handle(self, *args, **kwargs):
        smb_details = {
            "server_ip": settings.SERVER_IP,
            "username": settings.USERNAME,
            "password": settings.PASSWORD,
            "share_name": settings.SHARE_NAME,  # e.g., "LAP REPORT"
        }

        local_download_dir = os.path.join(settings.BASE_DIR, "downloads")
        os.makedirs(local_download_dir, exist_ok=True)

        self.stdout.write("Starting the processing of Excel files...")
        try:
            # Step 1: List folders in the share
            list_cmd = [
                "smbclient",
                f"//{smb_details['server_ip']}/{smb_details['share_name']}",
                f"-U{smb_details['username']}%{smb_details['password']}",
                "-m", "SMB2",
                "-c", "ls"
            ]

            self.stdout.write("🔹 Listing folders in the share...")
            result = subprocess.run(list_cmd, capture_output=True, text=True)

            if result.returncode != 0:
                self.stderr.write(self.style.ERROR("❌ Failed to list folders"))
                self.stderr.write(result.stderr)
                return

            folders = []
            for line in result.stdout.splitlines():
                line = line.strip()
                if not line:
                    continue
                # SMB 'ls' output: skip lines that are files or headers
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "D":  # "D" = directory
                    folders.append(parts[0])
                    self.stdout.write(f"📂 Found folder: {parts[0]}")

            # Step 2: Download Excel files from 'new_files' (adjust folder name)
            download_folder = "new_files"  # replace with exact folder name if needed
            download_cmd = [
                "smbclient",
                f"//{smb_details['server_ip']}/{smb_details['share_name']}",
                f"-U{smb_details['username']}%{smb_details['password']}",
                "-m", "SMB2",
                "-c", f'cd "{download_folder}"; mget *.xlsx'
            ]

            self.stdout.write(f"🔹 Downloading Excel files from '{download_folder}'...")
            result = subprocess.run(download_cmd, capture_output=True, text=True)

            if result.returncode != 0:
                self.stderr.write(self.style.ERROR("❌ Failed to download files"))
                self.stderr.write(result.stderr)
                return

            self.stdout.write(self.style.SUCCESS("✅ Files downloaded successfully"))

        except Exception as e:
            QmsLogs.objects.create(ip="0.0.0.0", level=1, message=str(e))
            self.stderr.write(self.style.ERROR(f"❌ Error: {str(e)}"))
