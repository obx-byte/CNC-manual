"""Shopfloor admin configuration and customizations for Django admin interface."""

from datetime import timedelta

from django.contrib import admin
from django.db.models import F, Q
from django.utils import timezone

from Shopfloor import models

from .models.CameraModels import MpiInspection
from .models.ExtraModels import (
    BackgroundProcess,
    CommonFolderLogs,
    DeviceConfig,
    MultigaugeData,
    QmsLogs,
    SampleOutput,
    SampleRs232,
    SSHLog,
)
from .models.FiModels import (
    HundredPercentInspection,
    HundredPercentReport,
    PdrReportData,
)
from .models.FoaModels import (
    Every24hrsData,
    FourMData,
    MajorBreakdownData,
    ProductChangeData,
)
from .models.InvoiceModels import BatchNo, Forging, HeatTreatment, Invoice, RawMaterial
from .models.OperationModels import Parameters, ProbesParameters, ProcessFlow
from .models.ProjectModels import PartNo, QmsProject, SapPlant
from .models.WoModels import ParameterControlEntry, WorkOrderNumber


class SapPlantAdmin(admin.ModelAdmin):
    """Admin for SapPlant."""

    list_display = ("plant", "code", "name")


class LogsAdmin(admin.ModelAdmin):
    """Admin for QmsLogs."""

    list_display = (
        "timestamp",
        "ip",
        "user",
        "get_user_first_name",
        "path",
        "level",
        "message",
    )
    list_filter = (
        "user",
        "ip",
        "path",
        "level",
    )
    search_fields = ("user__first_name", "user__username", "ip")
    date_hierarchy = "timestamp"

    def get_user_first_name(self, obj):
        """Get user's first name."""
        return obj.user.first_name if obj.user else "-"

    get_user_first_name.short_description = "Name"


class PartAdmin(admin.ModelAdmin):
    """Admin for PartNo."""

    list_display = (
        "part_number",
        "part_desc",
        "control_plan_no",
        "control_plan_rev_no",
        "created_at",
        "updated_at",
    )
    search_fields = ("part_number", "part_desc", "control_plan_no")
    ordering = ("part_number",)


class ProcessFlowAdmin(admin.ModelAdmin):
    """Admin for ProcessFlow."""

    list_display = (
        "operation_name",
        "part",
        "qc",
        "fiStatus",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "operation_name",
        "part__part_number",
    )
    list_filter = (
        "qc",
        "part",
        "operation_name",
    )
    ordering = ("-created_at",)

    def get_form(self, request, obj=None, change=False, **kwargs):
        """Return ModelForm with all fields not required."""
        form = super().get_form(request, obj, change=change, **kwargs)
        for field in form.base_fields.values():
            field.required = False
        return form


class InvalidLimitFilter(admin.SimpleListFilter):
    title = "Limit Validation"
    parameter_name = "limit_validation"

    def lookups(self, request, model_admin):
        return (("invalid", "LCL > UCL"),)

    def queryset(self, request, queryset):
        if self.value() == "invalid":
            return queryset.filter(lcl__gt=F("ucl"))
        return queryset


class ParametersAdmin(admin.ModelAdmin):
    """Admin for Parameters."""

    list_display = (
        "parameter_name",
        "inspection_type",
        "method_of_inspection",
        "tear_drop_no",
        "ucl",
        "lcl",
        "mean",
        "frequency_criteria",
        "critical_parameter",
        "get_control_plan_rev_no",  # ⭐ Added
        "created_at",
        "updated_at",
    )

    search_fields = (
        "parameter_name",
        "inspection_type",
        "method_of_inspection",
        "tear_drop_no",
        "ucl",
        "lcl",
        "mean",
        "processflow__part__control_plan_rev_no",  # ⭐ Added
        "processflow__part__part_number",  # Optional
    )

    list_per_page = 50

    list_filter = (
        "inspection_type",
        "processflow",
        "parameter_name",
        "method_of_inspection",
        "tear_drop_no",
        "ucl",
        "lcl",
        InvalidLimitFilter,
        "mean",
        # Optional: custom filter using related part field
        "processflow__part__control_plan_rev_no",  # ⭐ Works in Django 5+
    )

    ordering = ("-created_at",)

    def get_control_plan_rev_no(self, obj):
        try:
            return obj.processflow.part.control_plan_rev_no
        except:
            return "-"

    get_control_plan_rev_no.short_description = "Control Plan Rev No"
    get_control_plan_rev_no.admin_order_field = "processflow__part__control_plan_rev_no"

    def get_form(self, request, obj=None, change=False, **kwargs):
        form = super().get_form(request, obj, change=change, **kwargs)
        for field in form.base_fields.values():
            field.required = False
        return form


class WorkOrderNumberAdmin(admin.ModelAdmin):
    """Admin for WorkOrderNumber."""

    list_display = (
        "workOrderNumber",
        "part",
        # "get_control_plan_rev_no",
        "perWorkOrderQuantity",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "workOrderNumber",
        "part__part_number",  # Already present
        "part__control_plan_rev_no",  # ⭐ Add this line
        "part__control_plan_no",  # (Optional: if you want)
    )
    list_filter = ("part",)
    ordering = ("-created_at",)

    def get_control_plan_rev_no(self, obj):
        return obj.part.control_plan_rev_no

    get_control_plan_rev_no.short_description = "Control Plan Rev No"
    get_control_plan_rev_no.admin_order_field = "part__control_plan_rev_no"

    def get_form(self, request, obj=None, change=False, **kwargs):
        """Return ModelForm with all fields not required."""
        form = super().get_form(request, obj, change=change, **kwargs)
        for field in form.base_fields.values():
            field.required = False
        return form


@admin.action(description="Mark selected entries as OK")
def mark_status_ok(modeladmin, request, queryset):
    queryset.filter(status="NOT OK").update(status="OK")


class ParameterControlEntryAdmin(admin.ModelAdmin):
    """
    Optimized Admin for ParameterControlEntry.
    Reduces DB hits and improves load time significantly.
    """

    list_display = (
        "workorder_display",
        "processflow_display",
        "parameter_display",
        "tear_drop_no",
        "actualVal",
        "status",
        "actualStatus",
        "date",
        "approval",
        "created_at",
    )

    list_select_related = (
        "workorder",
        "processflow",
        "parameter",
    )

    list_filter = (
        "date",
        "approval",
        "processflow",
        "parameter__parameter_name",
        "actualVal",
        "parameter__ucl",
        "parameter__lcl",
        "status",
    )
    actions = [mark_status_ok]

    search_fields = (
        "workorder__workOrderNumber",
        "parameter__parameter_name",
        "tear_drop_no",
        "actualVal",
    )

    list_per_page = 50  # Reduce page size for performance

    @admin.display(ordering="workorder__workOrderNumber")
    def workorder_display(self, obj):
        return obj.workorder.workOrderNumber

    @admin.display(ordering="processflow__name")
    def processflow_display(self, obj):
        return obj.processflow.operation_name

    @admin.display(ordering="parameter__parameter_name")
    def parameter_display(self, obj):
        return f"{obj.parameter.parameter_name} --- {obj.parameter.ucl} --- {obj.parameter.lcl}"


class ParameterControlEntryAdmin(admin.ModelAdmin):

    list_display = (
        "workorder_display",
        "processflow_display",
        "parameter_display",
        "tear_drop_no",
        "actualVal",
        "status",
        "date",
        "shift",
        "approval",
        "created_at",
    )

    list_select_related = ("workorder", "processflow", "parameter")

    list_filter = (
        "date",
        "shift",
        "processflow",
        "status",
    )

    autocomplete_fields = (
        "workorder",
        "processflow",
        "parameter",
    )

    search_fields = (
        "workorder__workOrderNumber",
        "parameter__parameter_name",
        "tear_drop_no",
    )

    list_per_page = 30
    date_hierarchy = "date"
    show_full_result_count = False
    actions = [mark_status_ok]

    def get_queryset(self, request):
        cutoff = timezone.now().date() - timedelta(days=30)
        return (
            super()
            .get_queryset(request)
            .filter(date__gte=cutoff)
            .select_related("workorder", "processflow", "parameter")
            .only(
                "id",
                "date",
                "shift",
                "actualVal",
                "status",
                "approval",
                "tear_drop_no",
                "created_at",
                "workorder__workOrderNumber",
                "processflow__operation_name",
                "parameter__parameter_name",
                "parameter__ucl",
                "parameter__lcl",
            )
        )

    @admin.display(ordering="workorder__workOrderNumber")
    def workorder_display(self, obj):
        return obj.workorder.workOrderNumber

    @admin.display(ordering="processflow__operation_name")
    def processflow_display(self, obj):
        return obj.processflow.operation_name

    @admin.display(ordering="parameter__parameter_name")
    def parameter_display(self, obj):
        return f"{obj.parameter.parameter_name} | {obj.parameter.ucl} | {obj.parameter.lcl}"


class BackgroundProcessAdmin(admin.ModelAdmin):
    """Admin for BackgroundProcess."""

    list_display = (
        "client_ip",
        "is_running",
        "force_stop",
    )


class ProductChangeAdmin(admin.ModelAdmin):
    """Admin for ProductChangeData."""

    list_display = (
        "workorder",
        "processflows",
        "parameter_name",
        "tear_drop_no",
        "actual_val",
        "actualStatus",
        "date",
        "report",
        "approval",
        "created_at",
    )


class Every24HrsAdmin(admin.ModelAdmin):
    """Admin for Every24hrsData."""

    list_display = (
        "workorder",
        "processflows",
        "parameter_name",
        "tear_drop_no",
        "actual_val",
        "actualStatus",
        "date",
        "report",
    )


class MajorBreakdownAdmin(admin.ModelAdmin):
    """Admin for MajorBreakdownData."""

    list_display = (
        "workorder",
        "processflows",
        "parameter_name",
        "tear_drop_no",
        "actual_val",
        "actualStatus",
        "date",
        "report",
    )


class FourMAdmin(admin.ModelAdmin):
    """Admin for FourMData."""

    list_display = (
        "workorder",
        "processflows",
        "parameter_name",
        "tear_drop_no",
        "actual_val",
        "actualStatus",
        "date",
        "report",
    )


class HundredPercentInspectionAdmin(admin.ModelAdmin):
    """Admin for HundredPercentInspection."""

    list_display = (
        "id",
        "workorder",
        "quantity",
        "created_at",
    )
    list_filter = ("created_at",)
    search_fields = ("workorder__workorder_number",)
    readonly_fields = (
        "id",
        "created_at",
    )
    ordering = ("-created_at",)


class HundredPercentReportAdmin(admin.ModelAdmin):
    """Admin for HundredPercentReport."""

    list_display = (
        "id",
        "inspection",
        "processflows",
        "quantity_index",
        "parameter_name",
        "tear_drop_no",
        "qrcode_value",
        "actual_val",
        "actualStatus",
        "employee_code",
        "date",
        "time",
    )
    # list_filter = (
    #     "status",
    #     "shift",
    #     "inspection_type",
    #     "approval",
    #     "date",
    # )
    # search_fields = (
    #     "parameter_name",
    #     "employee_code",
    #     "tear_drop_no",
    # )
    #  readonly_fields = ("id", "date", "time")
    # ordering = ("-date", "-time")


class SSHLogAdmin(admin.ModelAdmin):
    """Admin for SSH Logs."""

    list_display = (
        "hostname",
        "timestamp",
    )
    list_filter = ("hostname", "timestamp")
    search_fields = ("hostname", "command", "stdout", "stderr")
    readonly_fields = ("timestamp", "hostname", "command", "stdout", "stderr")


class CommonFolderLogsAdmin(admin.ModelAdmin):
    """Admin for Common Folder Logs."""

    list_per_page = 350
    list_display = (
        "folder_name",
        "file_name",
        "status",
        "moved",
        "deleted",
        "timestamp",
    )
    list_filter = ("folder_name", "status", "moved", "deleted", "timestamp")
    search_fields = (
        "folder_name",
        "file_name",
        "file_path",
        "message",
        "error_details",
    )
    readonly_fields = (
        "folder_name",
        "file_name",
        "file_path",
        "status",
        "message",
        "error_details",
        "timestamp",
        "moved",
        "deleted",
    )


class QmsProjectAdmin(admin.ModelAdmin):
    """Admin for QMS Project."""

    list_display = ("title", "plant", "slug", "created_at", "updated_at")
    list_filter = ("plant", "created_at", "updated_at")
    search_fields = ("title", "slug", "plant__name")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")


class InvoiceAdmin(admin.ModelAdmin):
    """Admin for Invoice Model."""

    list_display = (
        "invoice_number",
        "invoice_date",
        "vendor_name",
        "material_description",
        "created_at",
        "updated_at",
    )
    list_filter = ("invoice_date", "vendor_name", "qmsproject")
    search_fields = (
        "invoice_number",
        "vendor_name",
        "material_description",
        "qmsproject__title",
    )
    readonly_fields = ("created_at", "updated_at")


class BatchNoAdmin(admin.ModelAdmin):
    """Admin for BatchNo Model."""

    list_display = (
        "batch_no",
        "batch_qty",
        "created_at",
        "updated_at",
    )
    list_filter = ("created_at", "updated_at")
    search_fields = ("batch_no", "invoice__invoice_number")
    readonly_fields = ("created_at", "updated_at")


class RawMaterialAdmin(admin.ModelAdmin):
    """Admin for Raw Material Model."""

    list_display = (
        "heat_number",
        "created_at",
        "updated_at",
    )
    list_filter = ("created_at", "updated_at")
    search_fields = ("heat_number", "invoice__invoice_number")
    readonly_fields = ("created_at", "updated_at")


class ForgingAdmin(admin.ModelAdmin):
    """Admin for Forging Model."""

    list_display = (
        "created_at",
        "updated_at",
    )
    search_fields = ("batch__batch_no",)
    list_filter = ("created_at", "updated_at")
    readonly_fields = ("created_at", "updated_at")


class HeatTreatmentAdmin(admin.ModelAdmin):
    """Admin for Heat Treatment Model."""

    list_display = (
        "charge_number",
        "created_at",
        "updated_at",
    )
    list_filter = ("created_at", "updated_at")
    search_fields = ("charge_number", "invoice__invoice_number")
    readonly_fields = ("created_at", "updated_at")


class DeviceConfigAdmin(admin.ModelAdmin):
    """Admin for Device Configuration Model."""

    list_display = ("hostname", "port", "username", "status")
    search_fields = ("hostname", "username", "status", "command")
    list_filter = ("status",)


class SampleOutputAdmin(admin.ModelAdmin):
    """Admin for Sample Output Model."""

    list_display = ("data_resp", "client_ip")
    search_fields = ("data_resp", "client_ip")
    list_filter = ("client_ip",)


class SampleRs232Admin(admin.ModelAdmin):
    """Admin for Sample Output Model."""

    list_display = ("data_resp", "client_ip")
    search_fields = ("data_resp", "client_ip")
    list_filter = ("client_ip",)


class PdrReportDataAdmin(admin.ModelAdmin):
    """Admin for PDR Report Data"""

    list_display = (
        "workorder",
        "processflows",
        "invoice_number",
        "parameter_name",
        "tear_drop_no",
        "actualVal",
        "date",
        "time",
        "report",
        "approval",
        "approved_by",
    )


class MpiInspectionAdmin(admin.ModelAdmin):
    """Admin for MpiInspection."""

    list_display = (
        "work_order_number",
        "employee_code",
        "charge_code",
        "batch_code",
        "part_code",
        "vendor_code",
        "status",
        "date_created",
        "time",
    )
    search_fields = (
        "work_order_number__workOrderNumber",
        "employee_code",
        "status",
        "batch_code",
        "part_code",
    )
    list_filter = ("status", "date_created")
    ordering = ("date_created",)


admin.site.register(QmsLogs, LogsAdmin)
admin.site.register(SapPlant, SapPlantAdmin)
admin.site.register(PartNo, PartAdmin)
admin.site.register(ProcessFlow, ProcessFlowAdmin)
admin.site.register(Parameters, ParametersAdmin)
admin.site.register(WorkOrderNumber, WorkOrderNumberAdmin)
admin.site.register(BackgroundProcess, BackgroundProcessAdmin)
admin.site.register(Every24hrsData, Every24HrsAdmin)
admin.site.register(ProductChangeData, ProductChangeAdmin)
admin.site.register(MajorBreakdownData, MajorBreakdownAdmin)
admin.site.register(FourMData, FourMAdmin)
admin.site.register(ParameterControlEntry, ParameterControlEntryAdmin)

admin.site.register(QmsProject, QmsProjectAdmin)
admin.site.register(Invoice, InvoiceAdmin)
admin.site.register(BatchNo, BatchNoAdmin)
admin.site.register(RawMaterial, RawMaterialAdmin)
admin.site.register(Forging, ForgingAdmin)
admin.site.register(HeatTreatment, HeatTreatmentAdmin)
admin.site.register(SampleOutput, SampleOutputAdmin)

admin.site.register(HundredPercentInspection, HundredPercentInspectionAdmin)
admin.site.register(HundredPercentReport, HundredPercentReportAdmin)
admin.site.register(DeviceConfig, DeviceConfigAdmin)
admin.site.register(SSHLog, SSHLogAdmin)
admin.site.register(CommonFolderLogs, CommonFolderLogsAdmin)
admin.site.register(SampleRs232, SampleRs232Admin)
admin.site.register(ProbesParameters)
admin.site.register(MultigaugeData)
admin.site.register(PdrReportData, PdrReportDataAdmin)
admin.site.register(MpiInspection, MpiInspectionAdmin)
