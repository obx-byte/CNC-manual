"""Service module for handling employee data fetching and syncing from external API."""

import requests
from decouple import config

from Accounts.models import Department, Operator, Plant


def get_employee_details(employee_code):
    """Retrieve employee details from external WELCOMEAPI."""
    welcome_api = config("WELCOMEAPI")

    try:
        token_response = requests.post(
            url=welcome_api, json={"apitype": "accesstoken"}, timeout=10
        )
        token_response.raise_for_status()
        token = token_response.json().get("token")
        if not token:
            return None

        res_json = {"apitype": "details", "username": employee_code}
        headers = {"Authorization": f"Bearer {token}"}
        details_response = requests.post(
            url=welcome_api, json=res_json, headers=headers, timeout=10
        )
        if details_response.status_code != 200:
            return None

        return details_response.json()
    except requests.RequestException:
        return None


def handle_plant(location_code, location_name):
    """Get or create a Plant object based on location code and name."""
    if location_code and location_name:
        plant, _ = Plant.objects.get_or_create(code=location_code, name=location_name)

        return plant
    return None


def handle_department(department_code, department_name):
    """Get or create a Department object."""
    if department_code and department_name:
        department, _ = Department.objects.get_or_create(
            code=department_code, name=department_name
        )

        return department
    return None


def handle_employee(operator_code, operator_name, emp_plant, emp_department):
    """Get or create an Operator object and update if necessary."""
    if not operator_code:
        return None

    operator, created = Operator.objects.get_or_create(
        operator_code=operator_code,
        defaults={
            "operator_name": operator_name,
            "plant": emp_plant,
            "department": emp_department,
        },
    )

    if not created:
        update_fields = []

        if not operator.operator_name and operator_name:
            operator.operator_name = operator_name
            update_fields.append("operator_name")

        if not operator.plant and emp_plant:
            operator.plant = emp_plant
            update_fields.append("plant")

        if not operator.department and emp_department:
            operator.department = emp_department
            update_fields.append("department")

        if update_fields:
            operator.save(update_fields=update_fields)

    return operator
