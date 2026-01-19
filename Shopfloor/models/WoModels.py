"""WoModels module for Shopfloor app (Work Order, Parameter Control, and 100% Inspection models)."""

import uuid
from datetime import datetime
from io import BytesIO

import qrcode
from django.core.files.base import ContentFile
from django.db import models
from django.utils import timezone

from Shopfloor.functions.FiService import save_final_inspection_data
from Shopfloor.utils.reuse import get_parameter_status

from ..functions.GetShiftService import get_shift
from .ExtraModels import TimeStampedModel
from .InvoiceModels import BatchNo
from .OperationModels import Parameters, ProbesParameters, ProcessFlow
from .ProjectModels import PartNo

# pylint: disable=R0801


class WorkOrderNumber(TimeStampedModel):
    """Model representing a work order number and its associated data."""

    id = models.UUIDField(
        default=uuid.uuid4, primary_key=True, editable=False, unique=True
    )
    part = models.ForeignKey(PartNo, on_delete=models.CASCADE, blank=True, null=True)
    batch_no = models.ForeignKey(
        BatchNo, on_delete=models.CASCADE, blank=True, null=True
    )
    perWorkOrderQuantity = models.CharField(max_length=30, blank=True, null=True)
    workOrderNumber = models.CharField(max_length=255, blank=True, null=True)
    qr_code = models.ImageField(
        upload_to="Qrcodes/WorkOrderNumber", blank=True, null=True
    )

    class Meta:
        """Meta options for WorkOrderNumber model."""

        indexes = [models.Index(fields=["created_at"])]

    def __str__(self):
        """Return the work order number as string representation."""
        return f"{self.workOrderNumber}"

    def save(self, *args, **kwargs):
        """Override save to generate and attach a QR code image."""
        if self.workOrderNumber:
            qr_data = self.workOrderNumber
            qr = qrcode.make(qr_data)
            buffer = BytesIO()
            qr.save(buffer, format="PNG")
            qr_image = ContentFile(buffer.getvalue(), f"qr_{self.workOrderNumber}.png")
            self.qr_code.save(f"qr_{self.workOrderNumber}.png", qr_image, save=False)
        super().save(*args, **kwargs)

    def get_shift(self, timestamp=None):
        """Get the shift for the given timestamp."""
        return get_shift(self, timestamp)

    def addPCD(
        self,
        parameter,
        operation_name,
        tear_drop_no,
        status,
        actualVal,
        actualStatus,
        employee_code,
        method_of_inspection=None,
        frequency=None,
        abnormal_situation=None,
        InspectionType=None,
        date=None,
        shift=None,
        machineNumber=None,
        request=None,
    ):
        """Add parameter control data (PCD) entry for this work order using FK model."""

        # 1. Find process flow & parameter objects
        try:
            process_flow = ProcessFlow.objects.get(
                part=self.part, operation_name=operation_name
            )
            param_obj = Parameters.objects.get(
                processflow=process_flow,
                parameter_name=parameter,
                tear_drop_no=tear_drop_no,
            )
        except (ProcessFlow.DoesNotExist, Parameters.DoesNotExist):
            return  # silently ignore, same as before

        # 2. Date/time and shift
        dt = timezone.now().astimezone()

        # Parse/normalize date
        if date:
            try:
                if isinstance(date, str):
                    date_obj = datetime.strptime(date, "%Y-%m-%d").date()
                elif isinstance(date, datetime):
                    date_obj = date.date()
                else:
                    date_obj = date  # assume date object
            except ValueError:
                date_obj = dt.date()
        else:
            date_obj = dt.date()

        time_str = dt.strftime("%I:%M %p")

        # shift: use argument if provided, otherwise auto-detect
        shift_val = self.get_shift(dt.timestamp()) if not shift else shift
        shift_label = (
            ["I", "II", "III"][shift_val - 1]
            if isinstance(shift_val, int)
            else shift_val
        )

        # 3. Compute frequency (reusing your same logic but via ORM)
        #    Look at ALL workorders for this part, same process, param, teardrop, shift, date
        all_entries = ParameterControlEntry.objects.filter(
            workorder__part=self.part,
            processflow=process_flow,
            parameter=param_obj,
            tear_drop_no=tear_drop_no,
            shift=shift_label,
            date=date_obj,
        ).exclude(frequency__isnull=True)

        all_frequencies = [
            e.frequency for e in all_entries if isinstance(e.frequency, int)
        ]

        # Parse frequency_criteria (e.g. "1/1", "5/10")
        try:
            criteria = param_obj.frequency_criteria or "1/1"
            start, interval = map(int, criteria.split("/"))
        except Exception:
            start, interval = 1, 1

        if frequency is None:
            if not all_frequencies:
                new_frequency = start
            else:
                last_entered = max(all_frequencies)
                new_frequency = max(
                    ((last_entered // interval) + 1) * interval,
                    last_entered + 1,
                )
        else:
            new_frequency = frequency

        # 4. Determine status (same logic as you had)
        if status is None and actualStatus is None:
            status = get_parameter_status(
                part=self.part,
                operation_name=operation_name,
                parameter=parameter,
                tear_drop_no=tear_drop_no,
                actual_val=actualVal,
            )

        if status is not None:
            try:
                ucl = param_obj.ucl
                lcl = param_obj.lcl
                if ucl is not None and lcl is not None:
                    status = "OK" if lcl <= float(actualVal) <= ucl else "NOT OK"
                else:
                    status = "Unknown"
            except (ValueError, TypeError):
                status = "Unknown"

        # 5. Create row in ParameterControlEntry instead of appending to JSON
        ParameterControlEntry.objects.create(
            workorder=self,
            processflow=process_flow,
            parameter=param_obj,
            tear_drop_no=tear_drop_no,
            date=date_obj,
            time=time_str,
            shift=shift_label,
            status=status,
            actualVal=actualVal,
            actualStatus=actualStatus,
            employee_code=employee_code,
            method_of_inspection=method_of_inspection,
            frequency=new_frequency,
            abnormal_situation=abnormal_situation,
            InspectionType=InspectionType,
            machineNumber=machineNumber,
        )


report_type = [
    ("Combined", "combined"),
    ("Individual", "individual"),
]


class ParameterControlEntry(TimeStampedModel):
    """
    Each row represents one parameter control data (PCD) entry
    that was previously inside WorkOrderNumber.parameterControlData JSON.
    """

    id = models.UUIDField(
        default=uuid.uuid4, primary_key=True, editable=False, unique=True
    )

    workorder = models.ForeignKey(
        WorkOrderNumber,
        on_delete=models.CASCADE,
        related_name="pcd_entries",
    )

    processflow = models.ForeignKey(
        ProcessFlow,
        on_delete=models.CASCADE,
        related_name="pcd_entries",
    )

    parameter = models.ForeignKey(
        Parameters,
        on_delete=models.CASCADE,
        related_name="pcd_entries",
    )

    tear_drop_no = models.CharField(max_length=50)

    # Previously stored inside JSON
    date = models.DateField()
    time = models.CharField(max_length=20)  # e.g. "01:23 PM"
    shift = models.CharField(max_length=10)  # "I", "II", "III"
    status = models.CharField(max_length=30, blank=True, null=True)

    actualVal = models.CharField(max_length=30, blank=True, null=True)
    actualStatus = models.CharField(max_length=30, blank=True, null=True)
    employee_code = models.CharField(max_length=30, blank=True, null=True)
    method_of_inspection = models.CharField(max_length=100, blank=True, null=True)
    frequency = models.PositiveIntegerField(blank=True, null=True)
    abnormal_situation = models.TextField(blank=True, null=True)
    InspectionType = models.CharField(max_length=50, blank=True, null=True)
    machineNumber = models.CharField(max_length=50, blank=True, null=True)

    approval = models.CharField(max_length=50, null=True, blank=True)
    approved_by = models.CharField(max_length=50, null=True, blank=True)
    inspection_id = models.CharField(max_length=50, null=True, blank=True)
    inspection_date = models.DateField(null=True, blank=True)
    inspection_time = models.TimeField(null=True, blank=True)
    entry = models.CharField(max_length=50, default="Automatic")

    class Meta:
        indexes = [
            models.Index(fields=["date"]),
            models.Index(fields=["shift"]),
            models.Index(fields=["workorder"]),
            models.Index(fields=["processflow"]),
            models.Index(fields=["parameter"]),
        ]

    def __str__(self):
        return f"{self.workorder} | {self.processflow} | {self.parameter} | {self.date} {self.time}"


report_type = [
    ("Combined", "combined"),
    ("Individual", "individual"),
]


class ProbeMeasurements(TimeStampedModel):
    """Model for storing probe measurements."""

    id = models.UUIDField(
        default=uuid.uuid4, primary_key=True, editable=False, unique=True
    )
    work_order = models.ForeignKey(WorkOrderNumber, on_delete=models.CASCADE)
    process = models.CharField(max_length=255, blank=True, null=True)
    parameter = models.CharField(max_length=255, blank=True, null=True)
    probe = models.ForeignKey(ProbesParameters, on_delete=models.CASCADE)
    operator = models.CharField(max_length=255, blank=True, null=True)
    date = models.DateField(null=True, blank=True)
    time = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=50, blank=True, null=True)
    shift = models.CharField(max_length=10, blank=True, null=True)
    value = models.DecimalField(max_digits=10, decimal_places=4)
