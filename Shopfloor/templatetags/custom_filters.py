"""Shopfloor custom template filters and tags."""

import json
import uuid
from datetime import datetime

from django import template

register = template.Library()


@register.filter
def get_param_info(param_map, args):
    """Access param_map with (parameter_name, processflow_id) key."""
    try:
        param_name, processflow_id = args.split(",", 1)
        processflow_uuid = uuid.UUID(processflow_id)
        return param_map.get((param_name, processflow_uuid))
    except (ValueError, AttributeError, TypeError):
        return None


@register.filter
def get(dict_obj, key):
    """Return dict[key] or empty string."""
    return dict_obj.get(key, "")


@register.filter(name="in_list")
def in_list(value, arg):
    """Check if value is present in a comma-separated string arg."""
    return value in arg.split(",")


@register.filter
def get_item(dictionary, key):
    """Return the value from dictionary for the given key."""
    return dictionary.get(key)


@register.filter
def get_list_item(lst, index):
    """Return the item at the given index from a list, or None if out of range."""
    try:
        return lst[index]
    except IndexError:
        return None


@register.filter
def str_to_date(value, date_format="%Y-%m-%d"):
    """Convert a string to a date object using the given format."""
    try:
        return datetime.strptime(value, date_format).date()
    except (ValueError, TypeError):
        return value


@register.filter
def get_parameter_value(parameter_control_data, parameter_name):
    """Extract parameter info from parameter_control_data for a given parameter_name."""
    # Parse JSON string if necessary
    if isinstance(parameter_control_data, str):
        try:
            parameter_control_data = json.loads(parameter_control_data)
        except json.JSONDecodeError:
            return None

    if isinstance(parameter_control_data, dict):
        return parameter_control_data.get(parameter_name)

    if isinstance(parameter_control_data, list):
        for entry in parameter_control_data:
            if entry.get("parameter_name") == parameter_name:
                return entry

    return None


@register.filter
def is_active(name, active_names):
    """Check if 'name' exists in the list 'active_names'."""
    if not name or not active_names:
        return False
    return name in active_names


@register.simple_tag
def get_active_names():
    """Returns a list of active names used in templates."""
    return [
        "PartWise - Operation,Parameters",
        "PartWise - OperationList",
        "PartWise - ParametersList",
        "PartWise - OperationDetail",
        "PartWise - ParametersDetail",
        "filter_part",
        "list_unique_parameters",
        "ReportForSpc",
        "Part-List",
        "Part-Report",
        "WorkOrder-List",
        "Workorder-Report",
        "Operation-Report",
        "SPC-List",
        "SPC-Report",
        "SafetyParam",
        "histoData",
        "ProcessFlow-Report",
        "pdrlist",
        "layoutReport",
        "pdrReport",
        "100Report",
        "foaPart",
        "FoaProcess",
        "foaPcList",
        "foaPcReport",
        "foa24List",
        "foa24Report",
        "foaMbList",
        "foaMbReport",
        "foa4mList",
        "foa4mReport",
    ]


@register.filter
def join_with_comma(value):
    """Join a list or tuple into a comma-separated string."""
    if isinstance(value, (list, tuple)):
        return ", ".join(map(str, value))
    return value


@register.filter
def dict_get(d, key):
    """Get a dictionary value in template."""
    if d and key in d:
        return d.get(key)
    return None
