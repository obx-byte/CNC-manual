function validateRow(row) {
	const ProcessName = row.querySelector('[id^="NewProcessName"]').value.trim();
	const ComponentNo = row.querySelector('[id^="NewComponentNo"]').value.trim();

	return ProcessName !== "" && ComponentNo !== "";
}

function submitProcess() {
	const ParameterData = [];
	const inputRows = document.querySelectorAll(".input-row");

	inputRows.forEach((row) => {
		const processName = row
			.querySelector('[name="NewProcessName[]"]')
			.value.trim();
		const componentNo = row
			.querySelector('[name="NewComponentNo[]"]')
			.value.trim();
		const qcCheckbox = row.querySelector('[name="NewQcCheckBox[]"]').checked;

		if (processName === "" || componentNo === "") {
			return;
		}

		if (qcCheckbox) {
			const extraInputs = row.querySelectorAll(".extra-inputs-container .row");

			extraInputs.forEach((extraRow) => {
				const extraTearDropNo = extraRow
					.querySelector('[name^="NewTearDropNo"]')
					.value.trim();
				const extraParameterName = extraRow
					.querySelector('[name^="NewparameterName"]')
					.value.trim();
				const extraMethodOfInspection = extraRow
					.querySelector('[name^="NewparameterInspection"]')
					.value.trim();
				const extraParameterType = extraRow
					.querySelector('[name^="NewparameterType"]')
					.value.trim();

				if (extraParameterType === "ShopFloor") {
					const ucl = extraRow
						.querySelector('[name^="NewExtraUcl"]')
						.value.trim();
					const lcl = extraRow
						.querySelector('[name^="NewExtraLcl"]')
						.value.trim();
					const mean = extraRow
						.querySelector('[name^="NewExtraMean"]')
						.value.trim();
					const Frequencies = extraRow
						.querySelector('[name^="selectedFrequencies"]')
						.value.trim();
					const frequencyCriteria = extraRow
						.querySelector('[name^="frequencyCriteria"]')
						.value.trim();
					const CriticalParameter = extraRow.querySelector(
						'[name^="NewExtraCritical"]'
					)?.checked
						? "on"
						: "";
					const CriticalParameterType = extraRow
						.querySelector('[name^="NewExtraCriticalType"]')
						.value.trim();

					if (
						extraTearDropNo ||
						extraParameterName === "" ||
						ucl === "" ||
						lcl === "" ||
						Frequencies
					) {
						return;
					}

					ParameterData.push({
						Process: { name: processName },
						ComponentNo: componentNo,
						Parameters: extraParameterName,
						TearDropNo: extraTearDropNo,
						MethodInspection: extraMethodOfInspection,
						ParameterType: extraParameterType,
						ucl: parseFloat(ucl),
						lcl: parseFloat(lcl),
						mean: parseFloat(mean),
						frequency: Frequencies,
						frequencyCriteria: frequencyCriteria,
						ManualStatus: "-",
						CriticalParameter: CriticalParameter,
						CriticalParameterType: CriticalParameterType,
					});
				} else if (extraParameterType === "Lab") {
					const ucl = extraRow
						.querySelector('[name^="NewExtraUcl"]')
						.value.trim();
					const lcl = extraRow
						.querySelector('[name^="NewExtraLcl"]')
						.value.trim();
					const mean = extraRow
						.querySelector('[name^="NewExtraMean"]')
						.value.trim();
					const Frequencies = extraRow
						.querySelector('[name^="selectedFrequencies"]')
						.value.trim();
					const frequencyCriteria = extraRow
						.querySelector('[name^="frequencyCriteria"]')
						.value.trim();
					const CriticalParameter = extraRow.querySelector(
						'[name^="NewExtraCritical"]'
					)?.checked
						? "on"
						: "";
					const CriticalParameterType = extraRow
						.querySelector('[name^="NewExtraCriticalType"]')
						.value.trim();

					if (
						extraParameterName === "" ||
						ucl === "" ||
						lcl === "" ||
						Frequencies
					) {
						return; // Skip if any required fields are empty
					}

					ParameterData.push({
						Process: { name: processName },
						ComponentNo: componentNo,
						Parameters: extraParameterName,
						TearDropNo: extraTearDropNo,
						MethodInspection: extraMethodOfInspection,
						ParameterType: extraParameterType,
						ucl: parseFloat(ucl),
						lcl: parseFloat(lcl),
						mean: parseFloat(mean),
						frequency: Frequencies,
						frequencyCriteria: frequencyCriteria,
						ManualStatus: "-",
						CriticalParameter: CriticalParameter,
						CriticalParameterType: CriticalParameterType,
					});
				} else if (extraParameterType === "Visual") {
					const manualStatus =
						extraRow
							.querySelector('[name^="NewExtraManualStatus"]')
							?.value.trim() || "Not Ok";
					const Frequencies = extraRow
						.querySelector('[name^="selectedFrequencies"]')
						.value.trim();
					const frequencyCriteria = extraRow
						.querySelector('[name^="frequencyCriteria"]')
						.value.trim();

					ParameterData.push({
						Process: { name: processName },
						ComponentNo: componentNo,
						Parameters: extraParameterName,
						TearDropNo: extraTearDropNo,
						MethodInspection: extraMethodOfInspection,
						ParameterType: extraParameterType,
						ucl: "-",
						lcl: "-",
						mean: "-",
						frequency: Frequencies,
						frequencyCriteria: frequencyCriteria,
						ManualStatus: "Not Ok",
						CriticalParameter: "",
						CriticalParameterType: "",
					});
				}
			});
		}
	});
}
