"""FiService utilities for handling final inspection data processing."""

import traceback
from datetime import datetime

from django.utils import timezone

from Shopfloor.utils.reuse import get_parameter_status

from ..models.OperationModels import Parameters, ProcessFlow
from ..utils.createLog import CreateLog
from .GetShiftService import get_shift


def get_process_flow(instance, operation_name):
    """Retrieve the ProcessFlow object for a part and operation name."""
    try:
        return ProcessFlow.objects.get(
            part=instance.part, operation_name=operation_name
        )
    except ProcessFlow.DoesNotExist:
        return None


def get_parameter(process_flow, parameter, tear_drop_no):
    """Retrieve the Parameters object for a process flow and parameter."""
    try:
        return Parameters.objects.get(
            processflow=process_flow,
            parameter_name=parameter,
            tear_drop_no=tear_drop_no,
        )
    except Parameters.DoesNotExist:

        return None


def ensure_nested_keys(final_data, operation_name, parameter, tear_drop_no):
    """Ensure the nested dictionary structure exists for inspection data."""
    final_data.setdefault(operation_name, {})
    final_data[operation_name].setdefault(parameter, {})
    final_data[operation_name][parameter].setdefault(tear_drop_no, [])


# pylint: disable=R0801
def format_date_time(date=None):
    """Format the date and time for inspection data."""
    dt = timezone.now().astimezone()
    if date:
        try:
            if isinstance(date, str):
                date = datetime.strptime(date, "%Y-%m-%d")
            formatted_date = date.strftime("%Y-%m-%d")
        except ValueError:
            formatted_date = dt.date().strftime("%Y-%m-%d")
    else:
        formatted_date = dt.date().strftime("%Y-%m-%d")

    formatted_time = dt.strftime("%I:%M %p")
    return formatted_date, formatted_time, dt


def determine_shift(instance, shift, dt):
    """Determine the shift value for the inspection."""
    if not shift:
        shift = get_shift(instance, dt.timestamp())
    return ["I", "II", "III"][shift - 1] if isinstance(shift, int) else shift


def determine_status(
    instance_part,
    operation_name,
    parameter,
    tear_drop_no,
    actualVal,
    status,
    actualStatus,
):
    """Determine the status for the inspection."""
    if status is None and actualStatus is None:
        status = get_parameter_status(
            part=instance_part,
            operation_name=operation_name,
            parameter=parameter,
            tear_drop_no=tear_drop_no,
            actual_val=actualVal,
        )
    if status is not None:
        try:
            param_obj = Parameters.objects.get(
                processflow__operation_name=operation_name,
                parameter_name=parameter,
                tear_drop_no=tear_drop_no,
            )
            ucl = param_obj.ucl
            lcl = param_obj.lcl
            status = "OK" if lcl <= float(actualVal) <= ucl else "NOT OK"
        except Parameters.DoesNotExist:
            status = "Unknown"
    return status


# pylint: disable=E1121
def save_final_inspection_data(
    instance,
    parameter,
    operation_name,
    tear_drop_no,
    status,
    actualVal,
    actualStatus,
    inspection_id,
    date=None,
    shift=None,
    request=None,
):
    """Save final inspection data to the instance's finalInspectionData field."""
    process_flow = get_process_flow(instance, operation_name)
    if not process_flow:
        return

    param_obj = get_parameter(process_flow, parameter, tear_drop_no, operation_name)
    if not param_obj:
        return

    ensure_nested_keys(
        instance.finalInspectionData, operation_name, parameter, tear_drop_no
    )

    formatted_date, formatted_time, dt = format_date_time(date)
    shift = determine_shift(instance, shift, dt)
    status = determine_status(
        instance.part,
        operation_name,
        parameter,
        tear_drop_no,
        actualVal,
        status,
        actualStatus,
    )

    instance.finalInspectionData[operation_name][parameter][tear_drop_no].append(
        {
            "date": str(formatted_date),
            "time": str(formatted_time),
            "actual_val": actualVal,
            "actualStatus": actualStatus,
            "status": status,
            "shift": shift,
            "inspection_id": inspection_id,
        }
    )

    try:
        instance.save()
    except:
        CreateLog(request, 2, traceback.format_exc())
