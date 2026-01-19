"""Inspection-related URL patterns for the Shopfloor app."""

from django.urls import path

from ..views.Inspection import FiViews, FoaViews, InprocessViews, MainInspViews

MainInspUrls = [
    path("inspectionPanel", MainInspViews.InspectionPanel, name="inspectionPanel"),
    path(
        "productionInspect/<uuid:part_id>",
        MainInspViews.ProductionInspectPanel,
        name="productionInspect",
    ),
    path(
        "processList/<uuid:part_id>",
        MainInspViews.ProcessList,
        name="processList",
    ),
]


InProcessUrls = [
    path(
        "approvalList/<uuid:part_id>/<uuid:process_id>",
        InprocessViews.ApprovalOrderList,
        name="approvalList",
    ),
    path(
        "approvalOrder/<uuid:workorder_id>/<uuid:process_id>",
        InprocessViews.ApproveWorkOrder,
        name="approvalOrder",
    ),
]


FiApprovalUrls = [
    path(
        "FiApprovalData/<uuid:part_id>", FiViews.FiApprovalData, name="FiApprovalData"
    ),
    path(
        "pdrapprove/<uuid:part_id>/<int:report_no>/",
        FiViews.PdrApprove,
        name="pdrapprove",
    ),
    path("submitpdrapprove", FiViews.submit_Pdr_approval, name="submitpdrapprove"),
    path(
        "hundredApprove/<uuid:work_order_id>",
        FiViews.hundredApprove,
        name="hundredApprove",
    ),
]


ProductChangeApproval = [
    path("foaAppPC/<uuid:processflow_id>/", FoaViews.FoaPcApproval, name="foa_App_pc"),
    path(
        "foa_pc_report/<uuid:processflow_id>/<int:report_number>/",
        FoaViews.FoaPcJSon,
        name="foa_pc_json",
    ),
    path("update_approvalPc/", FoaViews.FoaPcApproveJson, name="update_approval_pc"),
]

Every24Approval = [
    path("foaApp24/<uuid:processflow_id>/", FoaViews.Foa24Approval, name="foa_App_24"),
    path(
        "foa_24_report/<uuid:processflow_id>/<int:report_number>/",
        FoaViews.Foa24JSon,
        name="foa_24_json",
    ),
    path("update_approval24/", FoaViews.Foa24ApproveJson, name="update_approval_24"),
]

MajorBreakdownApproval = [
    path("foaAppMB/<uuid:processflow_id>/", FoaViews.FoaMbApproval, name="foa_App_mb"),
    path(
        "foa_mb_report/<uuid:processflow_id>/<int:report_number>/",
        FoaViews.FoaMbJson,
        name="foa_mb_json",
    ),
    path("update_approvalMb/", FoaViews.FoaMbApproveJson, name="update_approval_mb"),
]


fourmApproval = [
    path("foaApp4M/<uuid:processflow_id>/", FoaViews.Foa4mApproval, name="foa_App_4m"),
    path(
        "foa_4m_report/<uuid:processflow_id>/<int:report_number>/",
        FoaViews.Foa4mJson,
        name="foa_4m_json",
    ),
    path("update_approval4m/", FoaViews.Foa4mApproveJson, name="update_approval_4m"),
]


foaInspectionUrls = [
    path(
        "foaAppProcess/<uuid:part_id>",
        FoaViews.FoaApprovalProcess,
        name="foaAppProcess",
    ),
    *ProductChangeApproval,
    *Every24Approval,
    *fourmApproval,
    *MajorBreakdownApproval,
]


urlpatterns = [*MainInspUrls, *InProcessUrls, *FiApprovalUrls, *foaInspectionUrls]
