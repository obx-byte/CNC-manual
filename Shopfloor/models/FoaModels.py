"""FoaModels module for Shopfloor app (First-Off Approval data models)."""

import uuid

from django.db import models

from .ExtraModels import TimeStampedModel
from .OperationModels import ProcessFlow
from .ProjectModels import PartNo
from .WoModels import WorkOrderNumber


# pylint: disable=R0801
class Every24hrsData(TimeStampedModel):
    """Represents data collected every 24 hours for a part, work order, and process flow."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    part_no = models.ForeignKey(PartNo, on_delete=models.CASCADE)
    workorder = models.ForeignKey(WorkOrderNumber, on_delete=models.CASCADE)
    processflows = models.ForeignKey(ProcessFlow, on_delete=models.CASCADE)
    parameter_name = models.CharField(max_length=255, blank=True, null=True)
    tear_drop_no = models.CharField(max_length=240, blank=True, null=True)
    actual_val = models.CharField(max_length=255, blank=True, null=True)
    actualStatus = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=50, blank=True, null=True)
    shift = models.CharField(max_length=10, blank=True, null=True)
    employee_code = models.CharField(max_length=100, blank=True, null=True)
    inspection_type = models.CharField(max_length=100, blank=True, null=True)
    machine_number = models.CharField(max_length=100, blank=True, null=True)
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(auto_now_add=True)
    report = models.IntegerField(default=1)
    approval = models.CharField(max_length=40, default="pending")
    approved_by = models.CharField(max_length=60, blank=True, null=True)

    def save(self, *args, **kwargs):
        """Save the Every24hrsData entry and increment report number if needed."""
        existing_entry = (
            Every24hrsData.objects.filter(
                processflows=self.processflows,
                parameter_name=self.parameter_name,
                tear_drop_no=self.tear_drop_no,
            )
            .order_by("-date", "-time")
            .first()
        )

        if existing_entry:
            self.report = existing_entry.report + 1
        else:
            self.report = 1

        super().save(*args, **kwargs)

    def __str__(self):
        """Return a string representation of the Every24hrsData entry."""
        return f"{self.workorder} - {self.processflows} - {self.parameter_name}"


class ProductChangeData(TimeStampedModel):
    """Represents data for product change FOA events."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workorder = models.ForeignKey(WorkOrderNumber, on_delete=models.CASCADE)
    processflows = models.ForeignKey(
        ProcessFlow, on_delete=models.CASCADE, blank=True, null=True
    )
    parameter_name = models.CharField(max_length=255, blank=True, null=True)
    tear_drop_no = models.CharField(max_length=240, blank=True, null=True)
    actual_val = models.CharField(max_length=255, blank=True, null=True)
    actualStatus = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=50, blank=True, null=True)
    shift = models.CharField(max_length=10, blank=True, null=True)
    employee_code = models.CharField(max_length=100, blank=True, null=True)
    inspection_type = models.CharField(max_length=100, blank=True, null=True)
    machine_number = models.CharField(max_length=100, blank=True, null=True)
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(auto_now_add=True)
    report = models.IntegerField(default=1)
    approval = models.CharField(max_length=40, default="pending")
    approved_by = models.CharField(max_length=60, blank=True, null=True)

    def save(self, *args, **kwargs):
        """Save the ProductChangeData entry and increment report number."""
        existing_entries = ProductChangeData.objects.filter(
            processflows=self.processflows,
            parameter_name=self.parameter_name,
            tear_drop_no=self.tear_drop_no,
        ).order_by("date", "time")

        if not existing_entries.exists():
            self.report = 1
        else:
            record_count = existing_entries.count()
            self.report = (record_count // 2) + 1

        super().save(*args, **kwargs)


class MajorBreakdownData(TimeStampedModel):
    """Represents data for major breakdown FOA events."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    part_no = models.ForeignKey(PartNo, on_delete=models.CASCADE)
    workorder = models.ForeignKey(WorkOrderNumber, on_delete=models.CASCADE)
    processflows = models.ForeignKey(ProcessFlow, on_delete=models.CASCADE)
    parameter_name = models.CharField(max_length=255, blank=True, null=True)
    tear_drop_no = models.CharField(max_length=240, blank=True, null=True)
    actual_val = models.CharField(max_length=255, blank=True, null=True)
    actualStatus = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=50, blank=True, null=True)
    shift = models.CharField(max_length=10, blank=True, null=True)
    employee_code = models.CharField(max_length=100, blank=True, null=True)
    inspection_type = models.CharField(max_length=100, blank=True, null=True)
    machine_number = models.CharField(max_length=100, blank=True, null=True)
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(auto_now_add=True)
    report = models.IntegerField(default=1)
    approval = models.CharField(max_length=40, default="pending")
    approved_by = models.CharField(max_length=60, blank=True, null=True)

    def save(self, *args, **kwargs):
        """Save the MajorBreakdownData entry and increment report number if needed."""
        existing_entry = (
            MajorBreakdownData.objects.filter(
                processflows=self.processflows,
                parameter_name=self.parameter_name,
                tear_drop_no=self.tear_drop_no,
            )
            .order_by("-date", "-time")
            .first()
        )

        if existing_entry:
            self.report = existing_entry.report + 1
        else:
            self.report = 1  # Initialize if it's a new entry

        super().save(*args, **kwargs)

    def __str__(self):
        """Return a string representation of the MajorBreakdownData entry."""
        return f"{self.workorder} - {self.processflows} - {self.parameter_name}"


class FourMData(TimeStampedModel):
    """Represents data for Four M Change FOA events."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    part_no = models.ForeignKey(PartNo, on_delete=models.CASCADE)
    workorder = models.ForeignKey(WorkOrderNumber, on_delete=models.CASCADE)
    processflows = models.ForeignKey(ProcessFlow, on_delete=models.CASCADE)
    parameter_name = models.CharField(max_length=255, blank=True, null=True)
    tear_drop_no = models.CharField(max_length=240, blank=True, null=True)
    actual_val = models.CharField(max_length=255, blank=True, null=True)
    actualStatus = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=50, blank=True, null=True)
    shift = models.CharField(max_length=10, blank=True, null=True)
    employee_code = models.CharField(max_length=100, blank=True, null=True)
    inspection_type = models.CharField(max_length=100, blank=True, null=True)
    machine_number = models.CharField(max_length=100, blank=True, null=True)
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(auto_now_add=True)
    report = models.IntegerField(default=1)
    approval = models.CharField(max_length=40, default="pending")
    approved_by = models.CharField(max_length=60, blank=True, null=True)

    def save(self, *args, **kwargs):
        """Save the FourMData entry and increment report number if needed."""
        existing_entry = (
            FourMData.objects.filter(
                processflows=self.processflows,
                parameter_name=self.parameter_name,
                tear_drop_no=self.tear_drop_no,
            )
            .order_by("-date", "-time")
            .first()
        )

        if existing_entry:
            self.report = existing_entry.report + 1
        else:
            self.report = 1  # Initialize if it's a new entry

        super().save(*args, **kwargs)

    def __str__(self):
        """Return a string representation of the FourMData entry."""
        return f"{self.workorder} - {self.processflows} - {self.parameter_name}"
