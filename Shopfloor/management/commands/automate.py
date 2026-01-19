import os

from django.conf import settings
from django.core.management.base import BaseCommand

from Shopfloor.excelFilter import process_excel_to_response  # your existing Excel logic
from Shopfloor.models.ExtraModels import CommonFolderLogs, QmsLogs
from Shopfloor.smb_client import (
    create_date_folder,
    delete_file,
    download_excel_files,
    list_folders,
    move_file,
)


class Command(BaseCommand):
    help = "Automate downloading Excel files from SMB share and moving to old_files"

    def handle(self, *args, **kwargs):
        smb_details = {
            "server_ip": settings.SERVER_IP,
            "username": settings.USERNAME,
            "password": settings.PASSWORD,
            "share_name": settings.SHARE_NAME,
            "server_name": settings.SERVER_NAME,
        }

        local_download_dir = os.path.join(settings.BASE_DIR, "downloads")
        os.makedirs(local_download_dir, exist_ok=True)

        self.stdout.write("Starting the processing of Excel files...")

        try:
            folders = list_folders(smb_details)
            if not folders:
                self.stdout.write("No folders found in SMB share.")
                return

            for folder in folders:
                self.stdout.write(f"Checking folder: {folder}")
                files = download_excel_files(
                    smb_details, folder, local_dir=local_download_dir
                )

                print("files", files)

                for fpath in files:
                    file_name = os.path.basename(fpath)
                    log_entry = CommonFolderLogs.objects.create(
                        folder_name=folder,
                        file_name=file_name,
                        file_path=fpath,
                        status="Pending",
                        moved=False,
                        deleted=False,
                    )

                    try:
                        response = process_excel_to_response(fpath)

                        if response.get("status") == "success":
                            self.stdout.write(
                                f"Processed file successfully: {file_name}"
                            )

                            # Create date folder on SMB and move file
                            date_folder = create_date_folder(
                                smb_details, "Process Files", folder
                            )
                            move_file(smb_details, folder, file_name, date_folder)
                            log_entry.moved = True

                            # Delete original file
                            delete_file(smb_details, folder, file_name)
                            log_entry.deleted = True
                            log_entry.status = "Success"
                            log_entry.message = (
                                "Processed, moved, and deleted successfully"
                            )
                            self.stdout.write(f"Moved and deleted: {file_name}")

                        else:
                            log_entry.status = "Error"
                            log_entry.message = response.get("message")
                            self.stderr.write(
                                f"Error processing file {file_name}: {response.get('message')}"
                            )

                    except Exception as e:
                        log_entry.status = "Processing Error"
                        log_entry.message = str(e)
                        self.stderr.write(f"Failed processing {file_name}: {e}")
                        QmsLogs.objects.create(ip="0.0.0.0", level=1, message=str(e))

                    finally:
                        log_entry.save()
                        if os.path.exists(fpath):
                            os.remove(fpath)

            self.stdout.write(
                self.style.SUCCESS("✅ All Excel files processed successfully")
            )

        except Exception as e:
            QmsLogs.objects.create(ip="0.0.0.0", level=1, message=str(e))
            self.stderr.write(self.style.ERROR(f"❌ Error: {e}"))
