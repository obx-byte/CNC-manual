# pylint: disable=R0912,R0915
"""Shopfloor automation utilities for SMB and Excel processing."""

import os
import traceback
from datetime import datetime

import pandas as pd
from django.db import transaction
from smb.smb_structs import ProtocolError

# pylint: disable=E1101
from smb.SMBConnection import SMBConnection

from .models.ExtraModels import CommonFolderLogs, QmsLogs
from .models.OperationModels import Parameters
from .models.WoModels import WorkOrderNumber


def listFoldersInSMB(smb_details):
    """List folders in SMB root."""
    conn = None
    try:
        conn = SMBConnection(
            smb_details["username"],
            smb_details["password"],
            smb_details["client_name"],
            smb_details["server_name"],
            use_ntlm_v2=True,
            is_direct_tcp=True,
        )
        conn.connect(smb_details["server_ip"], 445)

        folders = conn.listPath(smb_details["share_name"], "/")
        folder_names = [
            folder.filename
            for folder in folders
            if folder.isDirectory
            and folder.filename not in [".", "..", "Process Files"]
        ]

        return folder_names

    except (OSError, IOError, ProtocolError) as exc:
        print("Error connecting to SMB:", exc)
        return []

    finally:
        if conn:
            conn.close()


def getDateFolderPath(smb_details, base_folder, folder_name):
    """Get date-based folder path on SMB with correct leading slash."""
    now = datetime.now()
    year = now.strftime("%Y")
    month = now.strftime("%B")
    day = now.strftime("%d")

    # Normalize base folder
    base = base_folder.strip("/")  # e.g., "Process Files"

    structured_folder_path = f"/{base}/{folder_name}/{year}/{month}/{day}"

    try:
        conn = SMBConnection(
            smb_details["username"],
            smb_details["password"],
            smb_details["client_name"],
            smb_details["server_name"],
            use_ntlm_v2=True,
            is_direct_tcp=True,
        )
        conn.connect(smb_details["server_ip"], 445)

        folders_to_create = [
            f"/{base}",
            f"/{base}/{folder_name}",
            f"/{base}/{folder_name}/{year}",
            f"/{base}/{folder_name}/{year}/{month}",
            structured_folder_path,
        ]

        for folder in folders_to_create:
            try:
                conn.listPath(smb_details["share_name"], folder)
            except:
                conn.createDirectory(smb_details["share_name"], folder)

        conn.close()
        return structured_folder_path

    except Exception as e:
        print("Error in getDateFolderPath:", e)
        return None


def processExcelFiles(smb_details, smb_base_folder="/Process Files"):
    """Process Excel files from SMB folders."""
    folders = listFoldersInSMB(smb_details)

    try:
        conn = SMBConnection(
            smb_details["username"],
            smb_details["password"],
            smb_details["client_name"],
            smb_details["server_name"],
            use_ntlm_v2=True,
            is_direct_tcp=True,
        )
        conn.connect(smb_details["server_ip"], 445)

        for folder in folders:
            try:
                print(f"Checking folder: {folder}")
                files = conn.listPath(smb_details["share_name"], f"/{folder}")

                for file in files:
                    if file.isDirectory or not (
                        file.filename.endswith(".xls")
                        or file.filename.endswith(".xlsx")
                    ):
                        continue

                    file_name = file.filename
                    file_path = f"/tmp/{file.filename}"

                    log_entry = CommonFolderLogs.objects.create(
                        folder_name=folder,
                        file_name=file_name,
                        file_path=file_path,
                        status="Pending",
                    )

                    with open(file_path, "wb") as local_file:
                        conn.retrieveFile(
                            smb_details["share_name"],
                            f"/{folder}/{file.filename}",
                            local_file,
                        )

                    try:
                        response = process_excel_to_response(file_path)

                        if response.get("status") == "success":
                            print(f"Processed file successfully: {file_name}")

                            date_folder_path = getDateFolderPath(
                                smb_details, smb_base_folder, folder
                            )

                            if date_folder_path:
                                smb_destination_path = f"{date_folder_path}/{file_name}"
                                with open(file_path, "rb") as f:
                                    conn.storeFile(
                                        smb_details["share_name"],
                                        smb_destination_path,
                                        f,
                                    )
                                log_entry.moved = True

                                try:
                                    conn.deleteFiles(
                                        smb_details["share_name"],
                                        f"/{folder}/{file_name}",
                                    )

                                    log_entry.deleted = True
                                    log_entry.status = "Success"
                                    log_entry.message = "Processed File Successfully"
                                    print(f"Copied and deleted: {file_name}")
                                except (OSError, IOError):
                                    print(f"Failed to delete {file_name}")
                                    log_entry.status = "Success with Deletion Failure"
                                    log_entry.message = (
                                        "File processed but deletion failed."
                                    )
                            else:
                                print(
                                    f"Failed to determine destination for: {file_name}"
                                )
                                log_entry.status = "Success but Not Moved"
                                log_entry.message = (
                                    "File processed but destination path not found."
                                )

                        else:
                            print(
                                f"Error processing file {file_name}: {response.get('message')}"
                            )
                            log_entry.status = "Error"
                            log_entry.message = response.get("message")

                    except (OSError, IOError, ValueError, KeyError):
                        print(f"Error processing file {file_name}")
                        log_entry.status = "Processing Error"
                        log_entry.message = "Error occurred while processing file."

                    finally:
                        log_entry.save()
                        if os.path.exists(file_path):
                            os.remove(file_path)

            except (OSError, IOError, ValueError, KeyError):
                print(f"Error processing folder {folder}")

        conn.close()
    except (OSError, IOError, ValueError, KeyError):
        print("Error accessing SMB")


def process_excel_to_response(file_stream):
    """Process Excel file and update work order."""
    errors = []

    try:
        data = pd.read_excel(file_stream, sheet_name=0, header=None)

        approved_by_index = data[
            data.iloc[:, 0].astype(str).str.contains("Approved By", na=False)
        ].index.min()

        if pd.notna(approved_by_index):
            parameters_observations = data.iloc[8:approved_by_index, [0, 1, 4]]
        else:
            parameters_observations = data.iloc[8:, [0, 1, 4]]

        parameters_observations = parameters_observations.dropna(how="all")
        parameters_observations.columns = ["Tear drop No", "Parameter", "Observation"]

        if isinstance(parameters_observations, pd.Series):
            parameters_observations = parameters_observations.to_frame().T

        metadata = {}
        try:
            metadata["Part Name"] = data.iloc[2, 1]
            metadata["Operator"] = data.iloc[2, 4]
            metadata["Part No"] = data.iloc[3, 1]
            metadata["Date"] = data.iloc[3, 4]
            metadata["Control Plan No"] = data.iloc[4, 0]
            metadata["Shift"] = data.iloc[4, 4]
            metadata["Inspection Instrument"] = data.iloc[5, 0]
            metadata["Work Order No"] = data.iloc[5, 4]
            metadata["Operation"] = data.iloc[6, 0]
            metadata["Component Number"] = data.iloc[6, 4]
            metadata["Machine Number"] = data.iloc[1, 5]
        except IndexError as e:
            errors.append(f"Index error: Missing expected data at {e}")

        # Normalize date
        date_result = convert_metadata_date(metadata, errors)
        if date_result["status"] != "error":
            metadata["Date"] = date_result["metadata"]["Date"]

        # Parse operation name (after ":")
        try:
            operation_name = metadata["Operation"]
            if ":" in operation_name:
                operation_name = operation_name.split(":", 1)[1].strip().upper()
            else:
                errors.append("Invalid operation name format.")
        except (KeyError, AttributeError) as e:
            errors.append(f"Error parsing operation name: {e}")

        # Find work order
        try:
            work_order_number = metadata["Work Order No"]
            work_order = WorkOrderNumber.objects.filter(
                workOrderNumber=work_order_number
            ).first()
            if not work_order:
                errors.append(f"Work order not found: {work_order_number}")
        except (KeyError, AttributeError) as e:
            errors.append(f"Error fetching work order: {e}")
            work_order = None

        # Required fields check
        required_fields = [
            "Operator",
            "Component Number",
            "Date",
            "Shift",
            "Operation",
        ]
        for field in required_fields:
            if field not in metadata or metadata[field] is None:
                errors.append(f"Missing required metadata field: {field}")

        # If basic checks already failed, no DB operation
        if not work_order or errors:
            return {"status": "error", "message": "; ".join(errors)}

        # Determine inspection type safely
        inspection_type = str(data.iloc[6, 2]).strip().upper()

        try:
            # 🔒 All DB writes happen inside a single transaction
            with transaction.atomic():
                for _, row in parameters_observations.iterrows():
                    tear_drop_no = str(row["Tear drop No"])
                    parameter = str(row["Parameter"]).strip()
                    observation = (
                        None
                        if pd.isna(row["Observation"])
                        else str(row["Observation"]).strip()
                    )

                    parameter_exists = Parameters.objects.filter(
                        tear_drop_no=tear_drop_no,
                        parameter_name__iexact=parameter.strip(),
                        processflow__operation_name__iexact=operation_name.strip(),
                    ).exists()

                    if not parameter_exists:
                        errors.append(
                            f"Parameter '{parameter}' with tear drop '{tear_drop_no}' "
                            f"does not exist in Parameters for operation '{operation_name}'."
                        )
                        continue

                    if inspection_type == "FINAL INSPECTION":
                        # Your existing FI method – assumed to now work with FK models
                        work_order.SaveFID(
                            parameter=parameter,
                            operation_name=operation_name,
                            tear_drop_no=tear_drop_no,
                            status=None,
                            actualVal=observation,
                            actualStatus=None,
                            inspection_id=str(metadata["Operator"]),
                            date=metadata["Date"],
                            shift=str(metadata["Shift"]),
                            machineNumber=metadata["Machine Number"],
                        )
                    else:
                        # PCD path → will create ParameterControlEntry rows via addPCD()
                        comp_no = metadata.get("Component Number")
                        freq_val = None
                        try:
                            if comp_no is not None and comp_no != "":
                                freq_val = int(comp_no)
                        except (TypeError, ValueError):
                            # if invalid, leave None; add error if you want it strict
                            errors.append(
                                f"Invalid Component Number for frequency: {comp_no}"
                            )

                        work_order.addPCD(
                            parameter=parameter,
                            operation_name=operation_name,
                            tear_drop_no=tear_drop_no,
                            status=None,
                            actualVal=observation,
                            actualStatus=None,
                            employee_code=str(metadata["Operator"]),
                            frequency=freq_val,
                            abnormal_situation=None,
                            InspectionType=inspection_type,
                            date=metadata["Date"],
                            shift=str(metadata["Shift"]),
                            machineNumber=metadata["Machine Number"],
                        )

                # If any row-level errors occurred, rollback the entire batch
                if errors:
                    raise ValueError("; ".join(errors))

            # If we reached here, everything committed successfully
            return {
                "status": "success",
                "message": "Work order updated successfully.",
            }

        except Exception as e:
            QmsLogs.objects.create(
                ip="0.0.0.0",
                level=1,
                message=traceback.format_exc(),
            )
            errors.append(f"Error updating work order: {str(e)}")

    except pd.errors.EmptyDataError:
        errors.append("Empty or invalid Excel file.")
    except (OSError, IOError, ValueError, KeyError) as e:
        errors.append(f"Unexpected error processing file: {e}")

    # Any error → no commit (atomic will have rolled back if inside)
    return {"status": "error", "message": "; ".join(errors)}


def convert_metadata_date(metadata, errors):
    """Convert and normalize date in metadata."""
    try:
        raw_date = metadata.get("Date")

        if isinstance(raw_date, (int, float)):
            excel_serial_date = int(raw_date)
            converted_date = datetime(1899, 12, 30) + pd.to_timedelta(
                excel_serial_date, unit="D"
            )
            metadata["Date"] = converted_date.date()

        elif isinstance(raw_date, str):
            try:
                raw_date = raw_date.split(" ")[0]

                if "." in raw_date and len(raw_date.split(".")) == 3:
                    converted_date = datetime.strptime(raw_date, "%d.%m.%Y")
                elif "-" in raw_date and len(raw_date.split("-")) == 3:
                    converted_date = datetime.strptime(raw_date, "%Y-%m-%d")
                elif "/" in raw_date and len(raw_date.split("/")) == 3:
                    converted_date = datetime.strptime(raw_date, "%d/%m/%Y")
                else:
                    raise ValueError("Unrecognized date format.")

                metadata["Date"] = converted_date.date()
            except ValueError:
                errors.append(
                    "Date format is incorrect. Expected YYYY-MM-DD, DD.MM.YYYY, or DD/MM/YYYY."
                )
                metadata["Date"] = None

        elif isinstance(raw_date, datetime):
            metadata["Date"] = raw_date.date()

        else:
            errors.append("Date format is incorrect.")
            metadata["Date"] = None

    except (ValueError, KeyError, AttributeError) as e:
        errors.append(f"Error converting date: {e}")
        metadata["Date"] = None

    if metadata["Date"] is None:
        return {
            "status": "error",
            "message": "Date format is incorrect. Work order not updated.",
        }

    return {"status": "success", "metadata": metadata}
