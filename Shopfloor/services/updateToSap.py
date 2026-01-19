"""Functionality to update data to SAP using specific BAPI calls."""

from .callBapi import call_bapi


def UpdateToSAP(sapMaterialCode, plant):
    """Update work order data in SAP for a given material code and plant."""

    wo_input_data = call_bapi(
        "ZPP_FM_MATWORKCENTER_DET",
        {"PLANT": plant, "OLD_MATERIAL": sapMaterialCode, "LV_FLAG": "W"},
    )

    wo_data = wo_input_data["data"].get("IT_PENDWO_DET", [])

    for item in wo_data:
        item["TR_FLAG"] = "X"

    update_response_for_wo = call_bapi(
        "ZPP_FM_MATWORKCENTER_DET",
        {
            "PLANT": plant,
            "OLD_MATERIAL": sapMaterialCode,
            "LV_FLAG": "R",
            "IT_PENDWO_DET": wo_data,
        },
    )

    return update_response_for_wo
