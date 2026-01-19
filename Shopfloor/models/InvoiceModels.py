"""InvoiceModels module for Shopfloor app
(Invoice, Batch, Raw Material, Forging, and Heat Treatment models)."""

import uuid

from django.db import models

from ..utils.createFilePath import (
    upload_ForgeInward,
    upload_ForgeSupplier,
    upload_HeatInward,
    upload_HeatSupplier,
    upload_RM_external_lab,
    upload_RM_internal_lab,
    upload_RM_inward_inspection,
    upload_RM_supplier_miltc,
)
from .ExtraModels import TimeStampedModel
from .ProjectModels import QmsProject


class Invoice(TimeStampedModel):
    """Represents an invoice in the system."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    qmsproject = models.ForeignKey(QmsProject, on_delete=models.SET_NULL, null=True)
    invoice_number = models.CharField(max_length=50)
    invoice_date = models.DateField()
    vendor_name = models.CharField(max_length=100, null=True)
    material_description = models.CharField(max_length=240, null=True)

    def __str__(self):
        """Return a string representation of the invoice."""
        return f"{self.invoice_number}"


class BatchNo(TimeStampedModel):
    """Represents a batch associated with an invoice."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    batch_no = models.CharField(max_length=50)
    batch_qty = models.CharField(max_length=50)
    invoice = models.ForeignKey(
        Invoice, on_delete=models.CASCADE, related_name="batches", null=True
    )

    def __str__(self):
        """Return a string representation of the batch number."""
        return f"{self.batch_no}"


class CreatedByMixin(models.Model):
    """Mixin for tracking who created each inspection report."""

    supplier_created_by = models.CharField(max_length=255, blank=True, null=True)
    inward_created_by = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        abstract = True


class RawMaterial(TimeStampedModel, CreatedByMixin):
    """Represents a raw material entry associated with an invoice."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE)
    heat_number = models.CharField(max_length=130, null=True)

    supplier_MILTC = models.FileField(upload_to=upload_RM_supplier_miltc, null=True)

    external_lab = models.FileField(upload_to=upload_RM_external_lab, null=True)
    external_created_by = models.CharField(max_length=255, blank=True, null=True)

    internal_lab = models.FileField(upload_to=upload_RM_internal_lab, null=True)
    internal_created_by = models.CharField(max_length=255, blank=True, null=True)

    inward_dimension_inspection = models.FileField(
        upload_to=upload_RM_inward_inspection, null=True
    )

    def __str__(self):
        """Return a string representation of the heat number."""
        return self.heat_number


class Forging(TimeStampedModel, CreatedByMixin):
    """Represents a forging entry associated with an invoice."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    invoice = models.OneToOneField(
        Invoice, on_delete=models.CASCADE, related_name="forging", blank=True, null=True
    )

    supplier_inspection_report = models.FileField(
        upload_to=upload_ForgeSupplier, null=True, blank=True
    )

    inward_inspection_report = models.FileField(
        upload_to=upload_ForgeInward, null=True, blank=True
    )

    def __str__(self):
        return f"Forging - {self.invoice.invoice_number}"


class HeatTreatment(TimeStampedModel, CreatedByMixin):
    """Represents a heat treatment entry associated with an invoice."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, null=True)
    charge_number = models.CharField(max_length=100, null=True)
    supplier_inspection_report = models.FileField(
        upload_to=upload_HeatSupplier, null=True
    )
    inward_inspection_report = models.FileField(upload_to=upload_HeatInward, null=True)

    def __str__(self):
        """Return a string representation of the heat treatment charge number."""
        return self.charge_number
