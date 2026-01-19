"""
This module defines URL patterns for inward-related views, including invoice,
batch, and heat treatment management.
"""

from django.urls import path

from ..views.Inward import MainViews, uploadForgeViews, uploadHtViews, uploadRmViews

mainUrls = [
    path("invoiceList", MainViews.InvoiceList, name="invoiceList"),
    path("batchList", MainViews.BatchList, name="batchList"),
    path("heatList", MainViews.HeatTreatmentList, name="heatList"),
    path("RmList", MainViews.RmList, name="RmList"),
    path("forgeView/<uuid:invoice_id>/", MainViews.forgeList, name="forgeView"),
    path("RmSet/<uuid:heat_id>/", MainViews.RmSet, name="RmSet"),
    path("heatSet/<uuid:heat_id>/", MainViews.HeatSet, name="heatSet"),
    path("get_invoice", MainViews.GetInvoiceDetails, name="get_invoice"),
    path("get_invoice_rm", MainViews.GetInvoiceDetailsForRm, name="get_invoice_rm"),
    path(
        "get_invoice_forge",
        MainViews.GetInvoiceDetailsForForge,
        name="get_invoice_forge",
    ),
    path("get_invoice_hm", MainViews.GetInvoiceDetailsForHM, name="get_invoice_hm"),
    path(
        "get_invoice_sample/", MainViews.get_invoice_sample, name="get_invoice_sample"
    ),
    path("save_invoice/", MainViews.save_invoice_data, name="save_invoice_data"),
]


forgeUrls = [
    path(
        "forge_supplier/",
        uploadForgeViews.upload_supplier_report,
        name="forge_supplier",
    ),
    path("forge_inward/", uploadForgeViews.upload_inward_report, name="forge_inward"),
]


heatUrls = [
    path(
        "heatSupplier/",
        uploadHtViews.upload_supplierInspection_report,
        name="heatSupplier",
    ),
    path(
        "heatInward/", uploadHtViews.upload_InwardInspection_report, name="heatInward"
    ),
]


rmurls = [
    path(
        "rm_supplier/",
        uploadRmViews.upload_supplierMiltc_report,
        name="rm_supplier",
    ),
    path(
        "rm_inward/",
        uploadRmViews.upload_InwardDimension_report,
        name="rm_inward",
    ),
    path(
        "rm_external/",
        uploadRmViews.upload_ExternalLab_report,
        name="rm_external",
    ),
    path(
        "rm_internal/",
        uploadRmViews.upload_InternalLab_report,
        name="rm_internal",
    ),
]

urlpatterns = [*forgeUrls, *rmurls, *mainUrls, *heatUrls]
