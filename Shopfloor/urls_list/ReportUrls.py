"""
This module defines URL patterns for report-related views, including part-wise,
work order, and operation reports.
"""

from django.urls import path

from ..views.report.FI import FiViews
from ..views.report.Foa import FoaViews
from ..views.report.InProcess import (
    ChartViews,
    OperationViews,
    PartWiseViews,
    WorkOrderViews,
)

partsReportUrls = [
    path("ReportForParts/", PartWiseViews.ReportForParts, name="ReportForParts"),
    path(
        "processflow_report/<uuid:part_id>/",
        PartWiseViews.OperationsReport,
        name="processflow_report",
    ),
    path(
        "parameters_report/<uuid:part_id>/",
        PartWiseViews.ParametersReport,
        name="parameters_report",
    ),
    path(
        "processflow_report_detail/<uuid:processflow_id>/",
        PartWiseViews.ProcessFlowReportDetail,
        name="processflow_report_detail",
    ),
    path(
        "parameters_report_detail/<uuid:parameter_id>/",
        PartWiseViews.ParametersReportDetail,
        name="parameters_report_detail",
    ),
]

spcReportUrls = [
    path("ReportForSpc/", ChartViews.ReportForSpc, name="ReportForSpc"),
    path(
        "SpcOperation/<uuid:part_id>/",
        ChartViews.SPC_ProcessFlow_report,
        name="SpcOperation",
    ),
    path(
        "SpcNormal/<uuid:processflow_id>/<uuid:part_id>/",
        ChartViews.SPC_ProcessFlowChart,
        name="SpcNormal",
    ),
]

woReportUrls = [
    path("filter_part/", WorkOrderViews.filter_part, name="filter_part"),
    path("filter-part-ajax/", WorkOrderViews.filter_part_ajax, name="filter_part_ajax"),
    path(
        "FunWorkOrderReport/<uuid:work_order_id>",
        WorkOrderViews.FunWorkOrderReport,
        name="FunWorkOrderReport",
    ),
]

HistoParamUrls = [
    path("safety/<uuid:part_id>/", ChartViews.SafetyParameters, name="safety"),
    path(
        "histogram/<uuid:parameter_id>/",
        ChartViews.HistoParam,
        name="histogram",
    ),
]

machineReportUrls = [
    path(
        "list_unique_parameters/",
        OperationViews.ListUniqueProcessFlow,
        name="list_unique_parameters",
    ),
    path(
        "parts/<str:processflow>",
        OperationViews.ShowProcessForParameter,
        name="ShowParameterForProcess",
    ),
]


FiUrls = [
    path("pdrlist", FiViews.FiPdrList, name="pdrlist"),
    path(
        "layoutreport/<uuid:part_id>",
        FiViews.FiLayoutReport,
        name="layoutreport",
    ),
    path(
        "reports/<uuid:part_id>/<int:report_no>/",
        FiViews.report_detail,
        name="report_detail",
    ),
    path(
        "inspection_report/<uuid:work_order_id>/",
        FiViews.inspection_report_view,
        name="inspection_report",
    ),
    path(
        "100perReportWo/<uuid:part_id>",
        FiViews.HundredInspectionWO,
        name="100perReportWo",
    ),
]

foaReportUrls = [
    path("foaPart", FoaViews.FoaPartList, name="foaPart"),
    path("foaProcess/<uuid:part_id>", FoaViews.FoaProcess, name="foaProcess"),
    path("foaPC/<uuid:processflow_id>/", FoaViews.FoaPcReport, name="foa_pc"),
    path(
        "foaPC/report/<uuid:processflow_id>/<int:report_number>/",
        FoaViews.FoaPcReportDetails,
        name="foaPC_report_detail",
    ),
    path("foa24/<uuid:processflow_id>/", FoaViews.Foa24Report, name="foa_24"),
    path(
        "foa24/report/<uuid:processflow_id>/<int:report_number>/",
        FoaViews.Foa24ReportDetails,
        name="foa24_report_detail",
    ),
    path("foaMB/<uuid:processflow_id>/", FoaViews.FoaMBReport, name="foa_mb"),
    path(
        "foaMB/report/<uuid:processflow_id>/<int:report_number>/",
        FoaViews.FoaMBReportDetails,
        name="foaMB_report_detail",
    ),
    path("foa4M/<uuid:processflow_id>/", FoaViews.Foa4mReport, name="foa_4m"),
    path(
        "foa4M/report/<uuid:processflow_id>/<int:report_number>/",
        FoaViews.Foa4mReportDetails,
        name="foa4M_report_detail",
    ),
]


InprocessUrls = [
    *partsReportUrls,
    *woReportUrls,
    *spcReportUrls,
    *machineReportUrls,
    *HistoParamUrls,
]

ReportUrls = [*InprocessUrls, *FiUrls, *foaReportUrls]

urlpatterns = [
    *ReportUrls,
]
