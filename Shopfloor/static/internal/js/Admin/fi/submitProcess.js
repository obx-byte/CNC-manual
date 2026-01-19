const csrftoken = document.getElementById("csrfTokenForFi").value;

document.addEventListener("DOMContentLoaded", function () {
	document
		.getElementById("submitProcessBtn")
		.addEventListener("click", submitProcess);
});

const partno_id = document.getElementById("partno-id").value;

function submitProcess() {
	const processName =
		document.querySelector('select[name="NewOperationname"]')?.value || "";
	const componentNo =
		document.querySelector('input[name="Newdrawingno"]')?.value || "";
	const qcCheckbox =
		document.querySelector('input[name="NewqcCheckbox"]')?.checked || false;

	const parameters = [];
	document
		.querySelectorAll("#extra-inputs-container .input-row1")
		.forEach((row) => {
			const TeardropNo =
				row.querySelector('input[name="NewTeardropno[]"]')?.value || "";
			const parameterName =
				row.querySelector('input[name="Newparametername[]"]')?.value || "";
			const inspectionType =
				row.querySelector('select[name="NewInspectionType[]"]')?.value || "";
			const MethodOfInspection =
				row.querySelector('input[name="Newmethodofinspection[]"]')?.value || "";
			const ucl = row.querySelector('input[name="Newucl[]"]')?.value || null;
			const lcl = row.querySelector('input[name="Newlcl[]"]')?.value || null;
			const mean = row.querySelector('input[name="Newmean[]"]')?.value || null;
			const critical_parameter_type =
				row.querySelector('select[name="NewExtraCriticalType[]"]')?.value ||
				null; //

			let critical_parameter = "off";
			if (
				critical_parameter_type === "S" ||
				critical_parameter_type === "C" ||
				critical_parameter_type === "M"
			) {
				critical_parameter = "on";
			}

			const manualStatus =
				row.querySelector('input[name="NewmanualStatus[]"]')?.value || null;

			parameters.push({
				TeardropNo,
				parameterName,
				inspectionType,
				MethodOfInspection,
				ucl,
				lcl,
				mean,
				manualStatus,
				critical_parameter,
				critical_parameter_type,
			});
		});

	$.ajax({
		url: "/submit-process/",
		type: "POST",
		headers: {
			"X-CSRFToken": csrftoken,
		},
		data: {
			partno_id: partno_id,
			process: processName,
			component_number: componentNo,
			qc: qcCheckbox,
			parameters: JSON.stringify(parameters),
			csrfmiddlewaretoken: csrftoken,
		},
		success: function (response) {
			if (response.success) {
				Swal.fire({
					title: "Success",
					text: response.message,
					icon: "success",
					confirmButtonText: "OK",
				}).then(() => {
					location.reload();
				});
			}
		},
		error: function () {
			Swal.fire({
				title: "Error",
				text: "Failed to submit the process.",
				icon: "error",
				confirmButtonText: "OK",
			});
		},
	});
}
