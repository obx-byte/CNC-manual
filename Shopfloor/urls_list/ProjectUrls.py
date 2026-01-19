"""
This module defines URL patterns for project-related views, including project creation
and dashboard functionalities.
"""

from django.urls import path

from Shopfloor.views.report.Dashboard import one

from ..views import DashboardViews, ProjectViews

projectUrls = [
    path("projectCreation", ProjectViews.ProjectCreation, name="projectCreation"),
    path("ProjectList", ProjectViews.ProjectList, name="ProjectList"),
]

# DashboardUrls = [
#     path("inprocessdashboard/", DashboardViews.Dashboard, name="inprocessdashboard"),
#     path(
#         "inprocessdashboard/<slug:slug>",
#         DashboardViews.Dashboard,
#         name="inprocessdashboard",
#     ),
# ]

chartUrls = [
    path("inprocessdashboard/", one.dashboard_home, name="inprocessdashboard"),
    path(
        "inprocessdashboard/<slug:slug>/",
        one.dashboard_home,
        name="inprocessdashboard",
    ),
    path("inprocessdashboard/<slug:slug>/summary/", one.dashboard_summary_api),
    path("inprocessdashboard/<slug:slug>/shift-data/", one.dashboard_shift_api),
    path("inprocessdashboard/<slug:slug>/machine-data/", one.dashboard_machine_api),
    path("inprocessdashboard/<slug:slug>/operation-data/", one.dashboard_operation_api),
    # ✅ New dashboard without OK/NOT OK
    path(
        "inprocessdashboard/<slug:slug>/volume-trend/", one.dashboard_volume_trend_api
    ),
    path(
        "inprocessdashboard/<slug:slug>/parts-performance/",
        one.dashboard_parts_performance_api,
    ),
]

urlpatterns = [*projectUrls, *chartUrls]
