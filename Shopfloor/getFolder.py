import os
import time
import traceback
from datetime import datetime

import pandas as pd
from smb.SMBConnection import SMBConnection

from .models.ExtraModels import CommonFolderLogs, QmsLogs
from .models.OperationModels import Parameters
from .models.WoModels import WorkOrderNumber

# ==============================================================
# 🔧 SMB Connection Helper (via IP)
# ==============================================================


def create_smb_connection(smb_details, retries=3, delay=3):
    """Create SMB connection using IP with retry mechanism."""
    attempt = 0
    while attempt < retries:
        try:
            conn = SMBConnection(
                smb_details["username"],
                smb_details["password"],
                smb_details.get("client_name", "local-client"),
                smb_details["server_ip"],  # use IP as server name
                use_ntlm_v2=True,
                is_direct_tcp=True,
            )
            connected = conn.connect(smb_details["server_ip"], 445)
            if connected:
                return conn
        except Exception as e:
            print(f"⚠️ Attempt {attempt + 1} failed: {e}")
            time.sleep(delay)
        attempt += 1

    print("❌ SMB connection failed after retries.")
    return None


# ==============================================================
# 📁 Folder Listing
# ==============================================================


def listFoldersInSMB(smb_details):
    """List folders in SMB root directory."""
    conn = create_smb_connection(smb_details)
    if not conn:
        return []

    try:
        folders = conn.listPath(smb_details["share_name"], "/")
        folder_names = [
            f.filename
            for f in folders
            if f.isDirectory and f.filename not in [".", "..", "Process Files"]
        ]
        return folder_names
    except Exception as e:
        print(f"❌ Error listing folders: {e}")
        return []
    finally:
        conn.close()


# ==============================================================
# 📅 Date Folder Path Creation
# ==============================================================


def getDateFolderPath(smb_details, base_folder, folder_name):
    """Create or get a date-based folder path on SMB."""
    now = datetime.now()
    year, month, day = now.strftime("%Y"), now.strftime("%B"), now.strftime("%d")
    structured_folder_path = f"{base_folder}/{folder_name}/{year}/{month}/{day}"

    conn = create_smb_connection(smb_details)
    if not conn:
        return None

    try:
        folders_to_create = [
            base_folder,
            f"{base_folder}/{folder_name}",
            f"{base_folder}/{folder_name}/{year}",
            f"{base_folder}/{folder_name}/{year}/{month}",
            structured_folder_path,
        ]

        for folder in folders_to_create:
            try:
                conn.listPath(smb_details["share_name"], folder)
            except Exception:
                conn.createDirectory(smb_details["share_name"], folder)

        return structured_folder_path
    except Exception as e:
        print(f"❌ Error creating date folder path: {e}")
        return None
    finally:
        conn.close()


# ==============================================================
# 📊 Excel Processing (Main Function)
# ==============================================================


def processExcelFiles(smb_details, smb_base_folder="/Process Files"):
    """Fetch Excel files via IP SMB, process them, then move and log results."""
    folders = listFoldersInSMB(smb_details)
    if not folders:
        print("⚠️ No folders found.")
        return

    conn = create_smb_connection(smb_details)
    if not conn:
        print("❌ Unable to access SMB server.")
        return

    for folder in folders:
        try:
            print(f"📂 Checking folder: {folder}")
            files = conn.listPath(smb_details["share_name"], f"/{folder}")

            for file in files:
                if file.isDirectory or not file.filename.lower().endswith(
                    (".xls", ".xlsx")
                ):
                    continue

                file_name = file.filename
                tmp_path = f"/tmp/{file_name}"

                # Log entry
                log_entry = CommonFolderLogs.objects.create(
                    folder_name=folder,
                    file_name=file_name,
                    file_path=tmp_path,
                    status="Pending",
                )

                # Download file
                with open(tmp_path, "wb") as local_file:
                    conn.retrieveFile(
                        smb_details["share_name"], f"/{folder}/{file_name}", local_file
                    )

                try:
                    response = process_excel_to_response(tmp_path)

                    if response.get("status") == "success":
                        print(f"✅ Processed: {file_name}")

                        date_folder_path = getDateFolderPath(
                            smb_details, smb_base_folder, folder
                        )

                        if date_folder_path:
                            dest_path = f"{date_folder_path}/{file_name}"
                            with open(tmp_path, "rb") as f:
                                conn.storeFile(smb_details["share_name"], dest_path, f)
                            log_entry.moved = True

                            try:
                                conn.deleteFiles(
                                    smb_details["share_name"], f"/{folder}/{file_name}"
                                )
                                log_entry.deleted = True
                                log_entry.status = "Success"
                                log_entry.message = "Processed and moved successfully."
                                print(f"🗂️ Moved + Deleted: {file_name}")
                            except Exception:
                                log_entry.status = "Success (Not Deleted)"
                                log_entry.message = "Processed, but deletion failed."
                                print(f"⚠️ Failed to delete {file_name}")
                        else:
                            log_entry.status = "Success (Not Moved)"
                            log_entry.message = (
                                "Processed, but destination path missing."
                            )

                    else:
                        log_entry.status = "Error"
                        log_entry.message = response.get("message")
                        print(
                            f"❌ Error processing {file_name}: {response.get('message')}"
                        )

                except Exception:
                    log_entry.status = "Processing Error"
                    log_entry.message = "Unexpected error during processing."
                    QmsLogs.objects.create(
                        ip="0.0.0.0", level=1, message=traceback.format_exc()
                    )

                finally:
                    log_entry.save()
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)

        except Exception as e:
            print(f"❌ Error processing folder '{folder}': {e}")

    conn.close()


# ==============================================================
# 📈 Excel Data Parsing and Work Order Update
# ==============================================================


def process_excel_to_response(file_stream):
    """Read Excel and update QMS database with inspection data."""
    errors = []

    try:
        data = pd.read_excel(file_stream, sheet_name=0, header=None)

        approved_by_index = data[
            data.iloc[:, 0].astype(str).str.contains("Approved By", na=False)
        ].index.min()
        parameters_observations = (
            data.iloc[8:approved_by_index, [0, 1, 4]]
            if pd.notna(approved_by_index)
            else data.iloc[8:, [0, 1, 4]]
        )
        parameters_observations = parameters_observations.dropna(how="all")
        parameters_observations.columns = ["Tear drop No", "Parameter", "Observation"]

        metadata = {}
        try:
            metadata.update(
                {
                    "Part Name": data.iloc[2, 1],
                    "Operator": data.iloc[2, 4],
                    "Part No": data.iloc[3, 1],
                    "Date": data.iloc[3, 4],
                    "Control Plan No": data.iloc[4, 0],
                    "Shift": data.iloc[4, 4],
                    "Inspection Instrument": data.iloc[5, 0],
                    "Work Order No": data.iloc[5, 4],
                    "Operation": data.iloc[6, 0],
                    "Component Number": data.iloc[6, 4],
                    "Machine Number": data.iloc[1, 5],
                }
            )
        except IndexError as e:
            errors.append(f"Missing metadata fields: {e}")

        date_result = convert_metadata_date(metadata, errors)
        if date_result["status"] == "error":
            return date_result

        operation_name = metadata.get("Operation", "")
        if ":" in operation_name:
            operation_name = operation_name.split(":", 1)[1].strip().upper()
        else:
            errors.append("Invalid operation format.")

        work_order_number = metadata.get("Work Order No")
        work_order = WorkOrderNumber.objects.filter(
            workOrderNumber=work_order_number
        ).first()
        if not work_order:
            errors.append(f"Work order not found: {work_order_number}")

        if errors:
            return {"status": "error", "message": "; ".join(errors)}

        for _, row in parameters_observations.iterrows():
            tear_drop_no, parameter, observation = (
                row["Tear drop No"],
                row["Parameter"],
                row["Observation"],
            )
            if not Parameters.objects.filter(
                parameter_name=str(parameter),
                processflow__operation_name=str(operation_name),
            ).exists():
                errors.append(
                    f"Parameter '{parameter}' not found in operation '{operation_name}'."
                )
                continue

            if data.iloc[6, 2] == "FINAL INSPECTION":
                work_order.SaveFID(
                    parameter=str(parameter),
                    operation_name=str(operation_name),
                    tear_drop_no=str(tear_drop_no),
                    status=None,
                    actualVal=observation,
                    actualStatus=None,
                    inspection_id=str(metadata["Operator"]),
                    date=metadata["Date"],
                    shift=str(metadata["Shift"]),
                    machineNumber=metadata["Machine Number"],
                )
            else:
                work_order.addPCD(
                    parameter=str(parameter),
                    operation_name=str(operation_name),
                    tear_drop_no=str(tear_drop_no),
                    status=None,
                    actualVal=observation,
                    actualStatus=None,
                    employee_code=str(metadata["Operator"]),
                    frequency=str(metadata["Component Number"]),
                    abnormal_situation=None,
                    InspectionType=None,
                    date=metadata["Date"],
                    shift=str(metadata["Shift"]),
                    machineNumber=metadata["Machine Number"],
                )

        if errors:
            return {"status": "error", "message": "; ".join(errors)}

        work_order.save()
        return {"status": "success", "message": "Work order updated successfully."}

    except Exception as e:
        QmsLogs.objects.create(ip="0.0.0.0", level=1, message=traceback.format_exc())
        errors.append(f"Unexpected Excel error: {e}")

    return {"status": "error", "message": "; ".join(errors)}


# ==============================================================
# 🗓️ Date Conversion Utility
# ==============================================================


def convert_metadata_date(metadata, errors):
    """Convert and normalize date in metadata."""
    try:
        raw_date = metadata.get("Date")
        if isinstance(raw_date, (int, float)):
            converted = datetime(1899, 12, 30) + pd.to_timedelta(
                int(raw_date), unit="D"
            )
            metadata["Date"] = converted.date()
        elif isinstance(raw_date, str):
            raw_date = raw_date.split(" ")[0]
            for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
                try:
                    metadata["Date"] = datetime.strptime(raw_date, fmt).date()
                    break
                except ValueError:
                    continue
            else:
                raise ValueError("Unrecognized date format.")
        elif isinstance(raw_date, datetime):
            metadata["Date"] = raw_date.date()
        else:
            raise ValueError("Unsupported date type.")
        return {"status": "success", "metadata": metadata}
    except Exception as e:
        errors.append(str(e))
        return {"status": "error", "message": "Invalid date format."}
