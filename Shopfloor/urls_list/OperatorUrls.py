"""
This module defines URL patterns for operator-related views, including QR code scanning,
parameter updates, and FOA processing.
"""

from django.urls import path

from ..views.Operator import (
    FiProcessingViews,
    FoaProcessingViews,
    PageViews,
    ProcessingViews,
    ScanViews,
    SubmissionViews,
    multigaugeViews,
)

PageUrls = [
    path("qrworkorder/", PageViews.ScanQrForWorkOrder, name="qrworkorder"),
    path(
        "scan_process_qr_page", PageViews.UpdateParameter, name="scan_process_qr_page"
    ),
    path("fiscanqr", PageViews.FiScanQr, name="fiscanqr"),
    path("fiUpdate", PageViews.FiUpdateParameter, name="fiUpdate"),
    path("multigauge_scan_qr", PageViews.MultigaugeScanQr, name="multigauge_scan_qr"),
    path("multigauge_update", PageViews.MultiGaugeUpdate, name="multigauge_update"),
]

foaUrls = [
    path("setup_foa", FoaProcessingViews.check_foa_parameter, name="setup_foa"),
    path(
        "foaNext/<uuid:work_order_id>/",
        FoaProcessingViews.check_foa_next,
        name="foaNext",
    ),
]


fiUrls = [
    path(
        "verify_assemble", FiProcessingViews.FiProcessAssemble, name="verify_assemble"
    ),
    path(
        "fi_next_param/<uuid:work_order_id>/",
        FiProcessingViews.FiNextParameter,
        name="fi_next_param",
    ),
    path(
        "fi_updateVal/<uuid:work_order_id>/",
        SubmissionViews.FiUpdateActualValues,
        name="fi_updateVal",
    ),
    path(
        "check-inspection/", FiProcessingViews.check_inspection, name="check_inspection"
    ),
    path(
        "create-inspection/",
        FiProcessingViews.create_inspection,
        name="create_inspection",
    ),
    path(
        "resume-inspection/",
        FiProcessingViews.resume_inspection,
        name="resume-inspection",
    ),
    path(
        "get-next-inspection-entry/",
        FiProcessingViews.get_next_inspection_entry,
        name="get_next_inspection_entry",
    ),
    path(
        "submit-inspection-entry/",
        FiProcessingViews.submit_inspection_entry,
        name="submit_inspection_entry",
    ),
    path(
        "get-process-parameters/",
        FiProcessingViews.get_process_parameters,
        name="get-process-parameters",
    ),
]

MGUrls = [
    path("VerifyProcessrMG/", multigaugeViews.MGProcessSetup, name="VerifyProcessMG"),
    path(
        "get_probe_values/", multigaugeViews.get_probe_values, name="get_probe_values"
    ),
]

ActionUrls = [
    path(
        "verify_process_qr_code/",
        ProcessingViews.scan_process_qr,
        name="verify_process_qr_code",
    ),
    path(
        "get_next_parameter/<uuid:work_order_id>/",
        ProcessingViews.get_next_parameter,
        name="get_next_parameter",
    ),
    path(
        "update_actual_values/<uuid:work_order_id>/",
        SubmissionViews.update_actual_values,
        name="update_actual_values",
    ),
]

ScanUrls = [
    path("verify_employee/", ScanViews.verify_employee, name="verify_employee"),
    path("stop_process/", ScanViews.stop_process, name="stop_process"),
    path("Rs232_response/", ScanViews.SendDataInput, name="Rs232_response"),
    path(
        "start-remote-command/",
        ScanViews.start_remote_command,
        name="start_remote_command",
    ),
]

urlpatterns = [*PageUrls, *ScanUrls, *ActionUrls, *foaUrls, *fiUrls, *MGUrls]
