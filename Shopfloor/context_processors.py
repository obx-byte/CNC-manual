"""
Context processors for providing user-specific data to templates,
such as role, plant, department, selected project, and IP address.
"""

from django.core.exceptions import ObjectDoesNotExist
from django.utils import timezone

from Accounts.models import Employee


def user_role(request):
    """
    Addsss authenticated user's role, plant, and department to the template context.
    Also updates the last_seen timestamp.

    Returns:
        dict: A dictionary with user_role, userPlant, and userDepartment.
    """
    if not request.user.is_authenticated:
        return {
            "user_role": None,
            "userPlant": None,
            "userDepartment": None,
        }

    try:
        user = Employee.objects.get(employee_code=request.user)
        user.last_seen = timezone.now()
        user.save()
        return {
            "user_role": user.role.role_id,
            "userPlant": user.plant.code if user.plant else None,
            "userDepartment": user.department.code if user.department else None,
        }
    except ObjectDoesNotExist:
        return {
            "user_role": None,
            "userPlant": None,
            "userDepartment": None,
        }


def selected_project(request):
    """Adds selected project ID from session to the template context."""
    return {"selected_project_id": request.session.get("selected_project_id")}


def getIPofUser(request):
    """Retrieves the user's IP address and adds it to the template context."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    ip = (
        x_forwarded_for.split(",")[0]
        if x_forwarded_for
        else request.META.get("REMOTE_ADDR")
    )
    return {"user_ip": ip}


def csp_nonce(request):
    """Retrieves CSP"""
    return {"csp_nonce": getattr(request, "csp_nonce", "")}  # fallback to empty string
