"""FolderViews for rendering Common Folder Logs in Shopfloor settings app."""

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from Accounts.models import Employee

from ...models.ExtraModels import CommonFolderLogs
from ...utils.createLog import CreateLog


@login_required(login_url="signin")
def CommonFolder(request):
    """Render the Common Folder Logs page with all folder log entries."""
    employee = Employee.objects.get(employee_code=request.user)

    if employee.role.role_id in ["5", "6"]:
        folders = CommonFolderLogs.objects.all().order_by("-timestamp")
        return render(
            request,
            "pages/CommonFolderLogs.html",
            {"folders": folders, "name": "folder"},
        )

    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")
