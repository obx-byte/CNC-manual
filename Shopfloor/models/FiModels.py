"""Model for storing final inspection data."""

import uuid

from django.db import models

from Shopfloor.models.ProjectModels import PartNo

from .ExtraModels import TimeStampedModel
from .OperationModels import ProcessFlow
from .WoModels import WorkOrderNumber


class PdrReportData(TimeStampedModel):
    """Represents data for product change FOA events."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workorder = models.ForeignKey(WorkOrderNumber, on_delete=models.CASCADE)
    processflows = models.ForeignKey(
        ProcessFlow, on_delete=models.CASCADE, blank=True, null=True
    )
    part = models.ForeignKey(PartNo, on_delete=models.CASCADE, blank=True, null=True)
    invoice_number = models.CharField(max_length=233, blank=True, null=True)
    parameter_name = models.CharField(max_length=255, blank=True, null=True)
    tear_drop_no = models.CharField(max_length=240, blank=True, null=True)
    actualVal = models.CharField(max_length=255, blank=True, null=True)
    actualStatus = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=50, blank=True, null=True)
    shift = models.CharField(max_length=10, blank=True, null=True)
    employee_code = models.CharField(max_length=100, blank=True, null=True)
    inspection_type = models.CharField(max_length=100, blank=True, null=True)
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(auto_now_add=True)
    report = models.IntegerField(default=1)
    approval = models.CharField(max_length=40, default="pending")
    approved_by = models.CharField(max_length=60, blank=True, null=True)

    def save(self, *args, **kwargs):
        """Save the ProductChangeData entry and increment report number."""
        existing_entries = PdrReportData.objects.filter(
            processflows=self.processflows,
            parameter_name=self.parameter_name,
            tear_drop_no=self.tear_drop_no,
        ).order_by("date", "time")

        if not existing_entries.exists():
            self.report = 1
        else:
            record_count = existing_entries.count()

            self.report = (record_count // 5) + 1

        super().save(*args, **kwargs)


class HundredPercentInspection(TimeStampedModel):
    """Model representing a 100% inspection for a work order."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workorder = models.OneToOneField(WorkOrderNumber, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    is_completed = models.BooleanField(default=False)

    current_quantity_index = models.PositiveIntegerField(default=0)
    current_param_index = models.PositiveIntegerField(default=0)
    param_type = models.CharField(
        max_length=10,
        choices=(("Single", "Single"), ("Multiple", "Multiple")),
        blank=True,
        null=True,
    )


# pylint: disable=R0801
class HundredPercentReport(TimeStampedModel):
    """Model representing a report entry for a 100% inspection."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    inspection = models.ForeignKey(HundredPercentInspection, on_delete=models.CASCADE)
    processflows = models.ForeignKey(
        ProcessFlow, on_delete=models.CASCADE, blank=True, null=True
    )
    method_of_inspection = models.CharField(max_length=100, blank=True, null=True)
    quantity_index = models.IntegerField(default=0)
    qrcode_value = models.TextField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)
    parameter_name = models.CharField(max_length=255, blank=True, null=True)
    tear_drop_no = models.CharField(max_length=240, blank=True, null=True)
    actual_val = models.CharField(max_length=255, blank=True, null=True)
    actualStatus = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=50, blank=True, null=True)
    shift = models.CharField(max_length=10, blank=True, null=True)
    employee_code = models.CharField(max_length=100, blank=True, null=True)
    inspection_type = models.CharField(max_length=100, blank=True, null=True)
    machine_number = models.CharField(max_length=100, blank=True, null=True)
    date = models.DateField(null=True, blank=True)
    time = models.TimeField(null=True, blank=True)
    report = models.IntegerField(default=1)
    approval = models.CharField(max_length=40, default="pending")
    approved_by = models.CharField(max_length=60, blank=True, null=True)
