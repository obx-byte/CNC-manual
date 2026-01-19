"""ProjectModels module for Shopfloor app (Project, Plant, Part, and Production Order models)."""

import uuid

from django.db import models
from django.utils.text import slugify

from Accounts.models import Plant

from .ExtraModels import TimeStampedModel


class SapPlant(TimeStampedModel):
    """Represents a SAP plant with a unique code and associated plant details."""

    code = models.CharField(max_length=4, primary_key=True)
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE)
    name = models.CharField(max_length=40)

    def __str__(self):
        """Return a string representation of the SAP plant code."""
        return f"{self.code}"


class QmsProject(TimeStampedModel):
    """Represents a QMS project with a unique identifier."""

    id = models.UUIDField(
        default=uuid.uuid4, primary_key=True, editable=False, unique=True
    )
    plant = models.ForeignKey(
        SapPlant, max_length=200, blank=True, null=True, on_delete=models.PROTECT
    )
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, max_length=200, blank=True)

    def save(self, *args, **kwargs):
        """Save the QmsProject instance, generating a slug if not already set."""
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        """Return a string representation of the QMS project title."""
        return self.title


class PartNo(TimeStampedModel):
    """Represents a part number associated with a QMS project."""

    id = models.UUIDField(
        default=uuid.uuid4, primary_key=True, editable=False, unique=True
    )
    qmsproject = models.ForeignKey(
        QmsProject, on_delete=models.CASCADE, blank=True, null=True
    )
    part_number = models.CharField(max_length=40)
    part_desc = models.CharField(max_length=250, blank=True, null=True)
    sapMaterialCode = models.CharField(max_length=50, blank=True, null=True)
    control_plan_no = models.CharField(max_length=50, blank=True, null=True)
    control_plan_rev_no = models.CharField(max_length=50, blank=True, null=True)
    production_order_qty = models.CharField(max_length=60, blank=True, null=True)

    def __str__(self):
        """Return a string representation of the part number."""
        return f"{self.part_number} --- {self.control_plan_rev_no}"


class ProductionOrderQty(TimeStampedModel):
    """Represents a production order quantity for a part."""

    id = models.UUIDField(default=uuid.uuid4, primary_key=True, editable=False)
    part_no = models.ForeignKey(
        PartNo, related_name="production_orders", on_delete=models.CASCADE
    )
    part_set = models.CharField(max_length=6, blank=True, null=True)
    production_order_qty = models.CharField(max_length=60, blank=True, null=True)
    batch_containers = models.CharField(max_length=40, blank=True, null=True)

    def __str__(self):
        """Return a string representation of the production order quantity and part number."""
        return f"{self.part_no} - {self.production_order_qty}"
