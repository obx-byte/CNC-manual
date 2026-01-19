"""Utility functions for generating file upload paths for Shopfloor documents."""

import os


def upload_RM_supplier_miltc(instance, filename):
    """Generate upload path for supplier MILTC raw material files."""
    extension = filename.split(".")[-1]
    new_filename = f"supplier_MILTC_{instance.pk}.{extension}"
    return os.path.join("uploads", "RawMaterial", "Supplier MILTC", new_filename)


def upload_RM_external_lab(instance, filename):
    """Generate upload path for external lab raw material files."""
    extension = filename.split(".")[-1]
    new_filename = f"external_lab_{instance.pk}.{extension}"
    return os.path.join("uploads", "RawMaterial", "External Lab", new_filename)


def upload_RM_internal_lab(instance, filename):
    """Generate upload path for internal lab raw material files."""
    extension = filename.split(".")[-1]
    new_filename = f"internal_lab_{instance.pk}.{extension}"
    return os.path.join("uploads", "RawMaterial", "Internal Lab", new_filename)


def upload_RM_inward_inspection(instance, filename):
    """Generate upload path for inward inspection raw material files."""
    extension = filename.split(".")[-1]
    new_filename = f"inward_inspection_{instance.pk}.{extension}"
    return os.path.join("uploads", "RawMaterial", "Inward Dimension", new_filename)


def upload_ForgeSupplier(instance, filename):
    """Generate upload path for forge supplier inspection files."""
    extension = filename.split(".")[-1]
    new_filename = f"forge_supplier_{instance.pk}.{extension}"
    return os.path.join("uploads", "Forge", "Supplier Inspection", new_filename)


def upload_ForgeInward(instance, filename):
    """Generate upload path for forge inward inspection files."""
    extension = filename.split(".")[-1]
    new_filename = f"forge_inward_{instance.pk}.{extension}"
    return os.path.join("uploads", "Forge", "Inward Inspection", new_filename)


def upload_HeatSupplier(instance, filename):
    """Generate upload path for heat treatment supplier inspection files."""
    extension = filename.split(".")[-1]
    new_filename = f"heat_supplier_{instance.pk}.{extension}"
    return os.path.join(
        "uploads", "Heat Treatment", "Supplier Inspection", new_filename
    )


def upload_HeatInward(instance, filename):
    """Generate upload path for heat treatment inward inspection files."""
    extension = filename.split(".")[-1]
    new_filename = f"heat_inward_{instance.pk}.{extension}"
    return os.path.join("uploads", "Heat Treatment", "Inward Inspection", new_filename)
