# pylint: disable=W0613,R0801


"""Service functions for handling PDR data."""

import traceback
from datetime import datetime

from django.utils import timezone

from ..models.FiModels import PdrReportData
from ..models.OperationModels import Parameters, ProcessFlow
from ..utils.createLog import CreateLog


def addPdrData(
    workOrder_ins,
    part,
    parameter_id,
    status,
    actualVal,
    actualStatus,
    employee_code,
    InspectionType=None,
    date=None,
    shift=None,
    request=None,
):
    """Add Pdr Data inspection data to the PdrReport model."""
    try:
        pass
    except ProcessFlow.DoesNotExist:

        return

    try:
        param_obj = Parameters.objects.get(id=parameter_id)
    except Parameters.DoesNotExist:

        return

    dt = timezone.now().astimezone()
    formatted_date = datetime.strptime(date, "%Y-%m-%d").date() if date else dt.date()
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
        PdrReportData.objects.create(
            workorder=workOrder_ins,
            part=part,
            processflows=param_obj.processflow,
            parameter_name=param_obj.parameter_name,
            tear_drop_no=param_obj.tear_drop_no,
            actualVal=actualVal,
            actualStatus=actualStatus,
            status=status,
            shift=shift,
            employee_code=employee_code,
            inspection_type=InspectionType,
            date=formatted_date,
            time=formatted_time,
        )
    except:
        CreateLog(request, 2, traceback.format_exc())
