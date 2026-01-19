import traceback
from datetime import datetime

import pandas as pd

from .models.ExtraModels import QmsLogs
from .models.OperationModels import Parameters, ProcessFlow
from .models.WoModels import ParameterControlEntry, WorkOrderNumber


def process_excel_to_response(file_stream):
    """Process Excel file and save into ParameterControlEntry instead of JSON."""
    errors = []

    try:
        data = pd.read_excel(file_stream, sheet_name=0, header=None)

        # Detect parameter rows (same logic)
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

        # Extract metadata
        metadata = {}
        try:
            metadata["Operator"] = data.iloc[2, 4]
            metadata["Part No"] = data.iloc[3, 1]
            metadata["Date"] = data.iloc[3, 4]
            metadata["Shift"] = data.iloc[4, 4]
            metadata["Work Order No"] = data.iloc[5, 4]
            metadata["Operation"] = data.iloc[6, 0]
            metadata["Component Number"] = data.iloc[6, 4]
            metadata["Machine Number"] = data.iloc[1, 5]
        except IndexError:
            return {"status": "error", "message": "Excel format mismatch."}

        # Fix date format
        date_result = convert_metadata_date(metadata, errors)
        if date_result["status"] == "error":
            return {"status": "error", "message": date_result["message"]}

        op_raw = metadata["Operation"]
        if ":" in op_raw:
            operation_name = op_raw.split(":", 1)[1].strip().upper()
        else:
            return {"status": "error", "message": "Invalid operation field format."}

        # Find WorkOrderNumber
        wo_number = metadata["Work Order No"]
        work_order = WorkOrderNumber.objects.filter(workOrderNumber=wo_number).first()
        if not work_order:
            return {"status": "error", "message": f"Work order not found: {wo_number}"}

        # Find processflow
        try:
            process_flow = ProcessFlow.objects.get(
                part=work_order.part, operation_name=operation_name
            )
        except ProcessFlow.DoesNotExist:
            return {
                "status": "error",
                "message": f"ProcessFlow not found for {operation_name}",
            }

        # Process each row (tear_drop, parameter, observation)
        for _, row in parameters_observations.iterrows():
            tear_drop_no = str(row["Tear drop No"]).strip()
            param_name = str(row["Parameter"]).strip()
            observation = row["Observation"]

            # Check parameter exists
            try:
                param_obj = Parameters.objects.get(
                    processflow=process_flow,
                    parameter_name__iexact=param_name,
                    tear_drop_no__iexact=tear_drop_no,
                )
            except Parameters.DoesNotExist:
                errors.append(
                    f"Parameter '{param_name}' (TD:{tear_drop_no}) not found for {operation_name}"
                )
                continue

            # Handle Final Inspection
            if str(data.iloc[6, 2]).strip().upper() == "FINAL INSPECTION":
                ParameterControlEntry.objects.create(
                    workorder=work_order,
                    processflow=process_flow,
                    parameter=param_obj,
                    tear_drop_no=tear_drop_no,
                    date=metadata["Date"],
                    time=datetime.now().strftime("%I:%M %p"),
                    shift=str(metadata["Shift"]),
                    actualVal=observation,
                    employee_code=str(metadata["Operator"]),
                    status=None,
                    frequency=None,
                    InspectionType="FINAL",
                    machineNumber=metadata["Machine Number"],
                )
                continue

            # ------- NORMAL PCD ENTRY (with frequency logic) -----------
            # Find today's already entered frequencies for same param
            existing = ParameterControlEntry.objects.filter(
                workorder__part=work_order.part,
                processflow=process_flow,
                parameter=param_obj,
                tear_drop_no=tear_drop_no,
                date=metadata["Date"],
                shift=str(metadata["Shift"]),
            ).exclude(frequency__isnull=True)

            existing_freqs = list(existing.values_list("frequency", flat=True))

            # Read criteria, compute next frequency
            try:
                start, interval = map(
                    int, (param_obj.frequency_criteria or "1/1").split("/")
                )
            except:
                start, interval = 1, 1

            if not existing_freqs:
                new_freq = start
            else:
                last = max(existing_freqs)
                new_freq = max(((last // interval) + 1) * interval, last + 1)

            # Determine OK / NOT OK
            try:
                if param_obj.ucl is not None and param_obj.lcl is not None:
                    status = (
                        "OK"
                        if param_obj.lcl <= float(observation) <= param_obj.ucl
                        else "NOT OK"
                    )
                else:
                    status = None
            except:
                status = None

            # Save into DB
            ParameterControlEntry.objects.create(
                workorder=work_order,
                processflow=process_flow,
                parameter=param_obj,
                tear_drop_no=tear_drop_no,
                date=metadata["Date"],
                time=datetime.now().strftime("%I:%M %p"),
                shift=str(metadata["Shift"]),
                status=status,
                actualVal=observation,
                employee_code=str(metadata["Operator"]),
                frequency=new_freq,
                InspectionType=None,
                machineNumber=metadata["Machine Number"],
            )

        if errors:
            return {"status": "error", "message": "; ".join(errors)}

        return {"status": "success", "message": "Work order updated successfully."}

    except Exception:
        QmsLogs.objects.create(message=traceback.format_exc(), level=1, ip="0.0.0.0")
        return {"status": "error", "message": "Fatal error processing file."}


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
