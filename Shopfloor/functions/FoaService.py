# pylint: disable=W0613,R0801

"""FoaService functions to add various types of FOA (First-Off Approval) data."""

import traceback
from datetime import datetime

from django.utils import timezone

from ..models.FoaModels import (
    Every24hrsData,
    FourMData,
    MajorBreakdownData,
    ProductChangeData,
)
from ..models.OperationModels import Parameters, ProcessFlow
from ..utils.createLog import CreateLog


def add24Data(
    workOrder_ins,
    parameter_id,
    process_id,
    tear_drop_no,
    status,
    actualVal,
    actualStatus,
    employee_code,
    InspectionType=None,
    date=None,
    shift=None,
    machineNumber=None,
    request=None,
):
    """Add 24-hour inspection data to the Every24hrsData model."""
    try:
        pass
    except ProcessFlow.DoesNotExist:

        return

    try:
        param_obj = Parameters.objects.get(id=parameter_id)
    except Parameters.DoesNotExist:

        return

    dt = timezone.now().astimezone()
    if date:
        try:
            if isinstance(date, str):
                date = datetime.strptime(date, "%Y-%m-%d").date()
            formatted_date = date
        except ValueError:
            formatted_date = dt.date()
    else:
        formatted_date = dt.date()

    formatted_time = dt.time()

    shift = workOrder_ins.get_shift(dt.timestamp()) if not shift else shift
    shift = ["I", "II", "III"][shift - 1] if isinstance(shift, int) else shift

    if status is None and actualStatus is None:
        try:
            ucl = param_obj.ucl
            lcl = param_obj.lcl
            status = "OK" if lcl <= float(actualVal) <= ucl else "NOT OK"
        except Parameters.DoesNotExist:
            status = "Unknown"

    if status is not None:
        try:
            ucl = param_obj.ucl
            lcl = param_obj.lcl
            status = "OK" if lcl <= float(actualVal) <= ucl else "NOT OK"
        except Parameters.DoesNotExist:
            status = "Unknown"

    try:
        Every24hrsData.objects.create(
            part_no=param_obj.processflow.part,
            workorder=workOrder_ins,
            processflows=param_obj.processflow,
            parameter_name=param_obj.parameter_name,
            tear_drop_no=tear_drop_no,
            actual_val=actualVal,
            actualStatus=actualStatus,
            status=status,
            shift=shift,
            employee_code=employee_code,
            inspection_type=InspectionType,
            machine_number=machineNumber,
            date=formatted_date,
            time=formatted_time,
        )
    except:
        CreateLog(request, 2, traceback.format_exc())


def addProductChangeData(
    workOrder_ins,
    parameter_id,
    process_id,
    tear_drop_no,
    status,
    actualVal,
    actualStatus,
    employee_code,
    InspectionType=None,
    date=None,
    shift=None,
    machineNumber=None,
    request=None,
):
    """Add product change inspection data to the ProductChangeData model."""
    try:
        pass
    except ProcessFlow.DoesNotExist:

        return

    try:
        param_obj = Parameters.objects.get(id=parameter_id)
    except Parameters.DoesNotExist:

        return

    dt = timezone.now().astimezone()
    if date:
        try:
            if isinstance(date, str):
                date = datetime.strptime(date, "%Y-%m-%d").date()
            formatted_date = date
        except ValueError:
            formatted_date = dt.date()
    else:
        formatted_date = dt.date()

    formatted_time = dt.time()

    shift = workOrder_ins.get_shift(dt.timestamp()) if not shift else shift
    shift = ["I", "II", "III"][shift - 1] if isinstance(shift, int) else shift

    if status is None and actualStatus is None:
        try:
            ucl = param_obj.ucl
            lcl = param_obj.lcl
            status = "OK" if lcl <= float(actualVal) <= ucl else "NOT OK"
        except Parameters.DoesNotExist:
            status = "Unknown"

    if status is not None:
        try:
            ucl = param_obj.ucl
            lcl = param_obj.lcl
            status = "OK" if lcl <= float(actualVal) <= ucl else "NOT OK"
        except Parameters.DoesNotExist:
            status = "Unknown"

    try:
        ProductChangeData.objects.create(
            workorder=workOrder_ins,
            processflows=param_obj.processflow,
            parameter_name=param_obj.parameter_name,
            tear_drop_no=param_obj.tear_drop_no,
            actual_val=actualVal,
            actualStatus=actualStatus,
            status=status,
            shift=shift,
            employee_code=employee_code,
            inspection_type=InspectionType,
            machine_number=machineNumber,
            date=formatted_date,
            time=formatted_time,
        )
    except:
        CreateLog(request, 2, traceback.format_exc())


def addMajorBreakdownData(
    workOrder_ins,
    parameter_id,
    process_id,
    tear_drop_no,
    status,
    actualVal,
    actualStatus,
    employee_code,
    InspectionType=None,
    date=None,
    shift=None,
    machineNumber=None,
    request=None,
):
    """Add major breakdown inspection data to the MajorBreakdownData model."""
    try:
        pass
    except ProcessFlow.DoesNotExist:

        return

    try:
        param_obj = Parameters.objects.get(id=parameter_id)
    except Parameters.DoesNotExist:

        return

    dt = timezone.now().astimezone()
    if date:
        try:
            if isinstance(date, str):
                date = datetime.strptime(date, "%Y-%m-%d").date()
            formatted_date = date
        except ValueError:
            formatted_date = dt.date()
    else:
        formatted_date = dt.date()

    formatted_time = dt.time()

    shift = workOrder_ins.get_shift(dt.timestamp()) if not shift else shift
    shift = ["I", "II", "III"][shift - 1] if isinstance(shift, int) else shift

    if status is None and actualStatus is None:
        try:
            ucl = param_obj.ucl
            lcl = param_obj.lcl
            status = "OK" if lcl <= float(actualVal) <= ucl else "NOT OK"
        except Parameters.DoesNotExist:
            status = "Unknown"

    if status is not None:
        try:
            ucl = param_obj.ucl
            lcl = param_obj.lcl
            status = "OK" if lcl <= float(actualVal) <= ucl else "NOT OK"
        except Parameters.DoesNotExist:
            status = "Unknown"

    try:
        MajorBreakdownData.objects.create(
            part_no=param_obj.processflow.part,
            workorder=workOrder_ins,
            processflows=param_obj.processflow,
            parameter_name=param_obj.parameter_name,
            tear_drop_no=tear_drop_no,
            actual_val=actualVal,
            actualStatus=actualStatus,
            status=status,
            shift=shift,
            employee_code=employee_code,
            inspection_type=InspectionType,
            machine_number=machineNumber,
            date=formatted_date,
            time=formatted_time,
        )
    except:
        CreateLog(request, 2, traceback.format_exc())


def addFourMchangeData(
    workOrder_ins,
    parameter_id,
    process_id,
    tear_drop_no,
    status,
    actualVal,
    actualStatus,
    employee_code,
    InspectionType=None,
    date=None,
    shift=None,
    machineNumber=None,
    request=None,
):
    """Add FourM change inspection data to the FourMData model."""
    try:
        pass
    except ProcessFlow.DoesNotExist:
        return

    try:
        param_obj = Parameters.objects.get(id=parameter_id)
    except Parameters.DoesNotExist:

        return

    dt = timezone.now().astimezone()
    if date:
        try:
            if isinstance(date, str):
                date = datetime.strptime(date, "%Y-%m-%d").date()
            formatted_date = date
        except ValueError:
            formatted_date = dt.date()
    else:
        formatted_date = dt.date()

    formatted_time = dt.time()

    shift = workOrder_ins.get_shift(dt.timestamp()) if not shift else shift
    shift = ["I", "II", "III"][shift - 1] if isinstance(shift, int) else shift

    if status is None and actualStatus is None:
        try:
            ucl = param_obj.ucl
            lcl = param_obj.lcl
            status = "OK" if lcl <= float(actualVal) <= ucl else "NOT OK"
        except Parameters.DoesNotExist:
            status = "Unknown"

    if status is not None:
        try:
            ucl = param_obj.ucl
            lcl = param_obj.lcl
            status = "OK" if lcl <= float(actualVal) <= ucl else "NOT OK"
        except Parameters.DoesNotExist:
            status = "Unknown"

    try:
        FourMData.objects.create(
            part_no=param_obj.processflow.part,
            workorder=workOrder_ins,
            processflows=param_obj.processflow,
            parameter_name=param_obj.parameter_name,
            tear_drop_no=tear_drop_no,
            actual_val=actualVal,
            actualStatus=actualStatus,
            status=status,
            shift=shift,
            employee_code=employee_code,
            inspection_type=InspectionType,
            machine_number=machineNumber,
            date=formatted_date,
            time=formatted_time,
        )
    except:
        CreateLog(request, 2, traceback.format_exc())
