"""getPCDService for retrieving and normalizing parameter control data (PCD)."""


def get_parameter_control_data(instance, operation_name, parameter, tear_drop_no):
    """Retrieve parameter control data for a specific operation, parameter, and tear drop number."""
    try:
        parameter_data = (
            instance.parameterControlData.get(operation_name, {})
            .get(parameter, {})
            .get(tear_drop_no, [])
        )

        for record in parameter_data:
            status = record.get("status", "").lower()
            if status == "ok":
                record["status"] = "OK"
            elif status in ["not ok", "not_ok"]:
                record["status"] = "NOT OK"

        return parameter_data

    except (KeyError, AttributeError, TypeError):
        return None
