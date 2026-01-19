"""AdminUrls module for Shopfloor app (Admin URL patterns)."""

from django.urls import path

from ..views.Admin import (
    AjaxViews,
    ControlPlanViews,
    FiViews,
    FoaViews,
    IndexViews,
    MainViews,
    TeachViews,
)
from ..views.api import ApiViews

ApiUrls = [
    path("rs232_data/", ApiViews.create_rs232_output, name="create_rs232_output"),
    path("multigaugedata/", ApiViews.createMultigaugeOutput, name="multigaugedata"),
]

FiUrls = [
    path("fiProcess/<uuid:part_id>/", FiViews.FiProcessSubmission, name="fiProcess"),
    path("submit-process/", FiViews.add_process, name="submit_process"),
]

FoaUrls = [
    path(
        "processTune/<uuid:part_id>/", FoaViews.FoaParametersTuning, name="processTune"
    ),
    path("FoaSubmit", FoaViews.update_FOA_Parameters, name="FoaSubmit"),
]

IndexUrls = [
    path("index/<uuid:partno>", IndexViews.Index, name="index"),
]

ControlUrls = [
    path(
        "updatePlan/<uuid:part_id>/",
        ControlPlanViews.UpdateControlPlan,
        name="update_plan",
    ),
]

MainUrls = [
    path("listpart", MainViews.PartnoList, name="listpart"),
    path(
        "workorder/<uuid:part_id>/",
        MainViews.WorkOrderBasedOnPart,
        name="WorkOrderBasedOnPart",
    ),
    path(
        "api/workorders/<uuid:part_id>/",
        MainViews.workorder_list_api,
        name="workorder_list_api",
    ),
    path(
        "print_qrcodes/<uuid:part_id>/", MainViews.print_qr_codes, name="print_qr_codes"
    ),
]

TeachUrls = [
    path("teachmaster/<uuid:part_id>/", TeachViews.TeachMaster, name="teachmaster"),
    path("probe-values/", TeachViews.probe_values, name="probe_values"),
    path("submit-min/", TeachViews.submit_min, name="submit_min"),
    path("submit-max/", TeachViews.submit_max, name="submit_max"),
]

AjaxUrls = [
    path("create_partno/<slug:slug>/", AjaxViews.create_part_no, name="create_partno"),
    path(
        "get_work_order_data/",
        AjaxViews.get_work_order_data,
        name="get_work_order_data",
    ),
    path(
        "get_process_machine_data/",
        AjaxViews.get_process_machine_data,
        name="get_process_machine_data",
    ),
    path(
        "check_workorder_numbers/",
        AjaxViews.check_work_order,
        name="check_workorder_numbers",
    ),
    path(
        "edit_process/<uuid:process_id>/", AjaxViews.edit_process, name="edit_process"
    ),
    path(
        "edit_parameter/<uuid:parameter_id>/",
        AjaxViews.edit_parameter,
        name="edit_parameter",
    ),
    path(
        "delete_parameter/<str:parameter_id>/",
        AjaxViews.delete_parameter,
        name="delete-parameter",
    ),
    path("add_parameter/", AjaxViews.add_parameter, name="add_parameter"),
    path(
        "work_order_submission/",
        AjaxViews.work_order_submission,
        name="workOrderSubmission",
    ),
]

urlpatterns = [
    *AjaxUrls,
    *MainUrls,
    *ControlUrls,
    *IndexUrls,
    *FiUrls,
    *FoaUrls,
    *ApiUrls,
    *TeachUrls,
]
