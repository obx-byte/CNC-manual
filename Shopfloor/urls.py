"""
This module defines the URL patterns for the Shopfloor application by aggregating
various URL configurations from different modules.
"""

from .urls_list.AdminUrls import urlpatterns as main_urls
from .urls_list.cameraUrls import urlpatterns as camera_urls
from .urls_list.InspectionUrls import urlpatterns as inspection_urls
from .urls_list.InwordUrls import urlpatterns as inward_urls
from .urls_list.OperatorUrls import urlpatterns as operator_urls
from .urls_list.ProjectUrls import urlpatterns as project_urls
from .urls_list.ReportUrls import urlpatterns as report_urls
from .urls_list.SettingsUrls import urlpatterns as settings_urls

urlpatterns = (
    project_urls
    + main_urls
    + settings_urls
    + operator_urls
    + inspection_urls
    + report_urls
    + inward_urls
    + camera_urls
)

handler404 = "Shopfloor.views.settings.ExtraViews.custom_404"
