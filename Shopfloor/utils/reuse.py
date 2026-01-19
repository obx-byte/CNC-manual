"""Utility functions for parameter status evaluation in Shopfloor app."""

from ..models.OperationModels import Parameters


def get_parameter_status(part, operation_name, parameter, tear_drop_no, actual_val):
    """Get the status of a parameter value for a given part, operation, and teardrop number."""
    try:
        param_obj = Parameters.objects.get(
            processflow__part=part,
            processflow__operation_name=operation_name,
            parameter_name=parameter,
            tear_drop_no=tear_drop_no,
        )
        ucl = param_obj.ucl
        lcl = param_obj.lcl
        status = "OK" if lcl <= float(actual_val) <= ucl else "NOT OK"
    except Parameters.DoesNotExist:
        status = "Unknown"
    return status
