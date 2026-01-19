"""Service to get machine numbers by process."""

from .callBapi import call_bapi


def get_machine_nos_by_process(material_code, plant_code, target_process_name):
    """Get machine numbers for a process given material and plant codes."""
    if not material_code or not plant_code:
        return []

    # Call the BAPI
    process_input_data = call_bapi(
        "ZPP_FM_MATWORKCENTER_DET",
        {"PLANT": plant_code, "OLD_MATERIAL": material_code, "LV_FLAG": "M"},
    )

    process_data = process_input_data["data"].get("IT_WORKCENTER_DET", [])

    # Structure the data by process
    process_dict = {}
    for item in process_data:
        process_name = item["MATERIAL"]
        machine_no = item["WORK_CENTER"]
        description = item.get("DESCRIPTION", "")

        if process_name not in process_dict:
            process_dict[process_name] = {
                "machine_nos": [],
                "description": description,
            }
        process_dict[process_name]["machine_nos"].append(machine_no)

    return process_dict.get(target_process_name, {}).get("machine_nos", [])
