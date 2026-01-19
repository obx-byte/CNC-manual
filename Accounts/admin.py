"""
Admin configuration for the Accounts app.

This module registers the Role, Plant, Department, Employee, and Operator models
with the Django admin interface, and provides custom admin classes for Employee and Operator.
"""

from django.contrib import admin
from .models import Role, Plant, Employee, Department, Operator


class EmployeeAdmin(admin.ModelAdmin):
    """
    Custom admin interface for the Employee model.
    Displays employee details and customizes the admin form.
    """

    list_display = (
        "employee_code",
        "employee_name",
        "role",
        "plant",
        "department",
        "last_seen",
        "created_at",
        "updated_at",
    )
    search_fields = ("employee_name", "employee_code__username", "email", "mobile")
    list_filter = ("dob", "doj", "last_seen", "created_at", "updated_at")
    date_hierarchy = "created_at"

    def get_form(self, request, obj=None, change=False, **kwargs):
        """
        Returns a ModelForm where all fields are set to not required.
        Args:
            request: The current admin request object.
            obj: The object being changed (if any).
            change: Boolean indicating if this is a change form.
            **kwargs: Additional keyword arguments.
        Returns:
            form: The modified ModelForm instance.
        """
        form = super().get_form(request, obj, change=change, **kwargs)
        for field in form.base_fields.values():
            field.required = False
        return form


class OperatorAdmin(admin.ModelAdmin):
    """
    Custom admin interface for the Operator model.
    Displays operator details and enables search and filtering.
    """

    list_display = ("operator_code", "operator_name", "plant", "department")
    search_fields = ("operator_code", "operator_name")
    list_filter = ("plant", "department")


admin.site.register(Role)
admin.site.register(Plant)
admin.site.register(Department)
admin.site.register(Employee, EmployeeAdmin)
admin.site.register(Operator, OperatorAdmin)
# Register your models here.
