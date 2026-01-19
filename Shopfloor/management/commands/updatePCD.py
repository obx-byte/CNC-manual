"""
Django management command to process new Excel files and move them to old_files.
"""

import traceback

from django.conf import settings
from django.core.management.base import BaseCommand

from Shopfloor.models.ExtraModels import QmsLogs

from ...automation import processExcelFiles


class Command(BaseCommand):
    """
    Django management command to process new Excel files and move them to old_files.
    """

    help = "Process new Excel files and move them to old_files."

    def handle(self, *args, **kwargs):
        """
        Main entry point for the management command.
        """
        self.stdout.write("Starting the processing of Excel files...")

        try:
            smb_details = {
                "server_ip": settings.SERVER_IP,
                "username": settings.USERNAME,
                "password": settings.PASSWORD,
                "share_name": settings.SHARE_NAME,
                "client_name": settings.CLIENT_NAME,
                "server_name": settings.SERVER_NAME,
            }

            processExcelFiles(smb_details)

            self.stdout.write(self.style.SUCCESS("Successfully processed Excel files."))

        except (OSError, IOError) as e:
            self.stderr.write(self.style.ERROR(f"File processing error: {str(e)}"))

            QmsLogs.objects.create(
                ip="0.0.0.0",
                level=2,
                message=str(e),
            )

        except Exception as e:
            # ✅ FULL TRACEBACK LOGGED
            full_trace = traceback.format_exc()

            QmsLogs.objects.create(
                ip="0.0.0.0",
                level=1,
                message=full_trace,
            )

            self.stderr.write(
                self.style.ERROR(f"Unexpected error processing files:\n{full_trace}")
            )
