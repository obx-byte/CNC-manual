"""Views for project creation and listing in the Shopfloor app."""

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render

from Accounts.models import Employee

from ..models.ProjectModels import QmsProject, SapPlant
from ..utils.createLog import CreateLog


def ProjectCreation(request):
    """Handle the creation of a new project."""
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request method"})

    projectTitle = request.POST.get("project_title")
    plant_code = request.POST.get("plant_id")

    if not (projectTitle and plant_code):
        return JsonResponse(
            {"success": False, "error": "Project title and plant are required"}
        )

    try:
        plant = SapPlant.objects.get(code=plant_code)
        project = QmsProject.objects.create(title=projectTitle, plant=plant)

        CreateLog(
            request,
            0,
            f"{project.title} Project Created for {project.plant} Plant",
        )

        return JsonResponse({"success": True})

    except SapPlant.DoesNotExist:
        return JsonResponse({"success": False, "error": "Plant not found"})

    except (ValueError, TypeError, QmsProject.DoesNotExist) as e:
        CreateLog(
            request,
            2,
            str(e),
        )
        return JsonResponse({"success": False, "error": str(e)})


def ProjectList(request):
    """Render the project list page, showing all projects and available plants."""

    if "selected_project_id" in request.session:
        del request.session["selected_project_id"]

    projectList = QmsProject.objects.all()

    plants = SapPlant.objects.all()

    return render(
        request,
        "Project/ProjectList.html",
        {
            "projectList": projectList,
            "name": "ProjectList",
            "plants": plants,
        },
    )
    