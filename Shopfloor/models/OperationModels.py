"""OperationModels module for Shopfloor app (Process Flow and Parameter models)."""

import uuid
from io import BytesIO

import qrcode
from django.core.files.base import ContentFile
from django.db import models

from .ExtraModels import TimeStampedModel
from .ProjectModels import PartNo


class ProcessFlow(TimeStampedModel):
    """Represents a process flow for a specific part."""

    id = models.UUIDField(
        default=uuid.uuid4, primary_key=True, editable=False, unique=True
    )

    part = models.ForeignKey(
        PartNo, related_name="processflow", on_delete=models.CASCADE
    )

    description = models.CharField(max_length=100, blank=True, null=True)
    operation_name = models.CharField(max_length=70)
    drawing_part_no = models.CharField(max_length=250, blank=True, null=True)
    machine_numbers = models.JSONField(default=list)
    fiStatus = models.BooleanField(default=False)
    mode = models.CharField(max_length=30, blank=True, null=True)

    qc = models.BooleanField(default=False)
    qr_code = models.ImageField(upload_to="Qrcodes/Processflow", blank=True, null=True)

    def __str__(self):
        """Return a string representation of the process flow."""
        return f"{self.operation_name}"

    def save(self, *args, **kwargs):
        """Save the ProcessFlow instance and generate a QR code image."""
        if self.operation_name:
            qr_data = self.id
            qr = qrcode.make(qr_data)

            buffer = BytesIO()
            qr.save(buffer, format="PNG")
            qr_image = ContentFile(buffer.getvalue(), f"qr_{self.operation_name}.png")

            self.qr_code.save(f"qr_{self.operation_name}.png", qr_image, save=False)

        super().save(*args, **kwargs)


Choices_Part = [
    ("ShopFloor", "shopfloor"),
    ("Lab", "lab"),
    ("Visual", "visual"),
    ("Multigauge", "Multigauge"),
]


class Parameters(TimeStampedModel):
    """Represents a parameter for a process flow."""

    id = models.UUIDField(
        default=uuid.uuid4, primary_key=True, editable=False, unique=True
    )
    tear_drop_no = models.CharField(max_length=20, blank=True, null=True)
    processflow = models.ForeignKey(
        ProcessFlow,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="ParameterProcess",
    )
    parameter_name = models.CharField(max_length=255, blank=True, null=True)
    inspection_type = models.CharField(
        choices=Choices_Part, max_length=30, blank=True, null=True
    )
    method_of_inspection = models.CharField(max_length=100, blank=True, null=True)
    manualStatus = models.CharField(max_length=30, blank=True, null=True)
    ucl = models.FloatField(blank=True, null=True)
    lcl = models.FloatField(blank=True, null=True)
    mean = models.FloatField(blank=True, null=True)
    frequency_criteria = models.CharField(max_length=10, blank=True, null=True)
    frequency = models.JSONField(default=list)
    critical_parameter = models.BooleanField(default=False)
    critical_parameter_type = models.CharField(max_length=10, blank=True, null=True)
    forEvery24hrs = models.BooleanField(default=False)
    productChange = models.BooleanField(default=False)
    majorBreakdown = models.BooleanField(default=False)
    fourMchange = models.BooleanField(default=False)
    isSubmit = models.BooleanField(default=False)
    isQrcode = models.BooleanField(default=False)

    def __str__(self):
        """Return a string representation of the parameter's process flow."""
        return f"{self.processflow}"


class ProbesParameters(TimeStampedModel):
    """Represents a probe parameter for a Parameter."""

    id = models.UUIDField(
        default=uuid.uuid4, primary_key=True, editable=False, unique=True
    )
    parameter = models.ForeignKey(
        Parameters,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="ProbeParameters",
    )
    probe_name = models.CharField(max_length=255, blank=True, null=True)
    specification = models.CharField(max_length=255, blank=True, null=True)
    minProbeValue = models.CharField(max_length=255, blank=True, null=True)
    maxProbeValue = models.CharField(max_length=255, blank=True, null=True)
    minManualvalue = models.CharField(max_length=255, blank=True, null=True)
    maxManualvalue = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        """Meta options for ProbesParameters."""

        unique_together = ("parameter", "probe_name")

    def __str__(self):
        """Return a string representation of the probe's process flow."""
        return f"{self.parameter} - {self.probe_name}"


# New model to store probe teach history (min/max values with timestamp)
class ProbeTeachHistory(models.Model):
    probe = models.ForeignKey(
        ProbesParameters, on_delete=models.CASCADE, related_name="teach_history"
    )
    min_value = models.CharField(max_length=255, blank=True, null=True)
    max_value = models.CharField(max_length=255, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"TeachHistory for {self.probe} at {self.timestamp}"
