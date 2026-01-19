from collections import defaultdict

from ..models.OperationModels import Parameters


def build_foa_pc_data(report_records, processflow, include_parameter_fields=True):
    grouped_data = defaultdict(lambda: {"FOA1": None, "FOA5": None})

    for product in report_records:
        key = (product.parameter_name, product.tear_drop_no)

        try:
            parameters = Parameters.objects.get(
                parameter_name=product.parameter_name,
                tear_drop_no=product.tear_drop_no,
                processflow=processflow,
            )
        except Parameters.DoesNotExist:
            parameters = None

        if grouped_data[key]["FOA1"] is None:
            grouped_data[key]["FOA1"] = product.actual_val or product.actualStatus
        else:
            grouped_data[key]["FOA5"] = product.actual_val or product.actualStatus

        if include_parameter_fields:
            if not grouped_data[key].get("parameter_data"):
                grouped_data[key]["parameter_data"] = {
                    "tear_drop_no": parameters.tear_drop_no if parameters else "",
                    "parameter_name": parameters.parameter_name if parameters else "",
                    "ucl": parameters.ucl if parameters else "",
                    "lcl": parameters.lcl if parameters else "",
                    "method_of_inspection": (
                        parameters.method_of_inspection if parameters else ""
                    ),
                    "critical_parameter_type": (
                        parameters.critical_parameter_type if parameters else ""
                    ),
                }
        else:
            grouped_data[key]["parameter_data"] = parameters

    metadata = {}
    if report_records.exists():
        last_product = report_records.last()
        metadata = {
            "date": last_product.date.strftime("%Y-%m-%d"),
            "time": last_product.time.strftime("%I:%M %p"),
            "operator": last_product.employee_code,
            "machine_number": last_product.machine_number,
        }
        # Add approval details only for HTML version
        if not include_parameter_fields:
            metadata["approval"] = last_product.approval
            metadata["approved_by"] = last_product.approved_by

    return grouped_data, metadata
