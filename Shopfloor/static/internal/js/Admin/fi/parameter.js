const csrftoken = document.getElementById("csrfTokenForFi").value;

function updateInputFields() {
	const parameterType = document.getElementById("parameter_type").value;
	document.getElementById("dynamic-fields").innerHTML =
		generateInputFields(parameterType);
}

// Global function to generate input fields based on parameter type
function generateInputFields(parameterType) {
	let inputFields = `
            <input type="text" id="teardrop_no" class="form-control mt-3" placeholder="Tear Drop No">
            <input type="text" id="parameter_name" class="form-control mt-3" placeholder="Parameter Name">
            <input type="text" id="method_of_inspection" class="form-control mt-3" placeholder="Method of Inspection">
            <select id="parameter_type" class="form-control mt-3" name="NewparameterType" onchange="updateInputFields()">
                <option value="" disabled ${
									!parameterType ? "selected" : ""
								}>Select Type</option>
                <option value="ShopFloor" ${
									parameterType === "ShopFloor" ? "selected" : ""
								}>ShopFloor</option>
                <option value="Lab" ${
									parameterType === "Lab" ? "selected" : ""
								}>Lab</option>
                <option value="Visual" ${
									parameterType === "Visual" ? "selected" : ""
								}>Visual</option>
            </select>
        `;

	if (parameterType === "ShopFloor" || parameterType === "Lab") {
		inputFields += `
                <input type="text" id="lcl" class="form-control mt-3" placeholder="Min" oninput="validateInputsAndCalculateMean()">
                <input type="text" id="ucl" class="form-control mt-3" placeholder="Max" oninput="validateInputsAndCalculateMean()">
                <input type="text" id="mean" class="form-control mt-3" placeholder="Mean" disabled>
            `;
	} else if (parameterType === "Visual") {
		inputFields += `
                <input type="text" id="manual_status" class="form-control mt-3" placeholder="Manual Status" disabled value="Not Ok">
            `;
	}

	return inputFields;
}

// Main function to add parameter
function addParameter(processflowId) {
	processflowIdCheck = processflowId;

	const initialParameterType = "ShopFloor";

	// Show SweetAlert modal with dynamically generated fields
	Swal.fire({
		title: "Add Parameter",
		html: `
                <div id="dynamic-fields">${generateInputFields(
									initialParameterType
								)}</div>
            `,
		focusConfirm: false,
		showCancelButton: true,
		confirmButtonText: "Save Parameter",
		cancelButtonText: "Cancel",
		preConfirm: () => {
			const tearDropNo = document.getElementById("teardrop_no").value;
			const parameterName = document.getElementById("parameter_name").value;
			const methodofInspection = document.getElementById(
				"method_of_inspection"
			).value;
			const parameterType = document.getElementById("parameter_type").value;
			const ucl = parseFloat(document.getElementById("ucl")?.value || 0);
			const lcl = parseFloat(document.getElementById("lcl")?.value || 0);
			const mean = (ucl + lcl) / 2; // Calculate mean

			// Validate the input fields
			if (!parameterName) {
				Swal.fire("Error", "Parameter Name is required.", "error");
				return false;
			}

			if (!tearDropNo) {
				Swal.fire("Error", "Tear Drop No is required.", "error");
				return false;
			}

			if (!methodofInspection) {
				Swal.fire("Error", "Method Of Inspection is required.", "error");
				return false;
			}

			if (!parameterType) {
				Swal.fire("Error", "Inspection Type is required.", "error");
				return false;
			}

			if (parameterType === "ShopFloor" || parameterType === "Lab") {
				// Validate UCL and LCL
				if (isNaN(ucl) || isNaN(lcl)) {
					Swal.fire("Error", "UCL and LCL must be valid numbers.", "error");
					return false;
				}

				if (ucl < lcl) {
					Swal.fire(
						"Error",
						"UCL should be greater than or equal to LCL.",
						"error"
					);
					return false;
				}
			}

			return {
				tearDropNo: tearDropNo,
				parameter_name: parameterName,
				methodofInspection: methodofInspection,
				parameter_type: parameterType,
				ucl: ucl,
				lcl: lcl,
				mean: mean.toFixed(2),
				process_flow_id: processflowIdCheck.toString(),
			};
		},
	}).then((result) => {
		if (result.isConfirmed) {
			$.ajax({
				url: "{% url 'add_parameter' %}",
				type: "POST",
				data: JSON.stringify({
					tearDropNo: result.value?.tearDropNo || null,
					parameter_name: result.value?.parameter_name || null,
					methodInspection: result.value?.methodofInspection || null,
					parameter_type: result.value?.parameter_type || null,
					ucl: result.value?.ucl || null,
					lcl: result.value?.lcl || null,
					mean: result.value?.mean || null,
					process_flow_id: processflowIdCheck.toString(),
				}),
				contentType: "application/json",
				headers: {
					"X-CSRFToken": csrftoken,
				},
				success: function (response) {
					Swal.fire("Parameter Added", response.message, "success").then(() => {
						location.reload();
					});
				},
				error: function (xhr) {
					const errorMsg = xhr.responseJSON
						? xhr.responseJSON.error
						: "Could not add parameter";
					Swal.fire("Error", errorMsg, "error");
				},
			});
		} else if (result.isDismissed) {
			console.log("Add parameter action canceled");
		}
	});
}

// This function will be triggered on every input change for UCL and LCL
function validateInputsAndCalculateMean() {
	const uclInput = document.getElementById("ucl");
	const lclInput = document.getElementById("lcl");
	const meanInput = document.getElementById("mean");

	const ucl = parseFloat(uclInput.value);
	const lcl = parseFloat(lclInput.value);

	// Validate and update the Mean field
	if (!isNaN(ucl) && !isNaN(lcl)) {
		if (ucl < lcl) {
			// Show an error if UCL is less than LCL
			Swal.fire({
				icon: "error",
				title: "Oops...",
				text: "UCL should be greater than or equal to LCL.",
			});

			// Clear the inputs to indicate invalid data
			uclInput.value = "";
			lclInput.value = "";
			meanInput.value = "";
		} else {
			// Calculate the mean if UCL and LCL are valid
			meanInput.value = ((ucl + lcl) / 2).toFixed(2);
		}
	} else {
		// Clear the mean if inputs are invalid
		meanInput.value = "";
	}
}

function editParameter(parameterId) {
	// Get the row container to access its data attributes
	const parameterRow = document.getElementById(`parameter-${parameterId}`);
	if (!parameterRow) {
		console.error("Parameter row not found for ID:", parameterId);
		Swal.fire("Error", "Parameter row not found.", "error");
		return;
	}

	const parameterName = document.getElementById(
		`parameter-name-${parameterId}`
	).value;
	const parameterType = parameterRow.getAttribute("data-parameter-type");
	const TearDropNo = document.getElementById(
		`teardrop-no-${parameterId}`
	).value;
	const MethodOfInspection = document.getElementById(
		`method-inspection-${parameterId}`
	).value;

	let ucl, lcl, mean, manualStatus;

	if (parameterType === "ShopFloor") {
		ucl = document.getElementById(`ucl-${parameterId}`).value;
		lcl = document.getElementById(`lcl-${parameterId}`).value;
		mean = document.getElementById(`mean-${parameterId}`).value;

		Swal.fire({
			title: "Edit Machine Parameter",
			html: `<div class="container">
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-TearDropNo" class="form-label label-sm">Tear Drop No :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="swal-TearDropNo" class="form-control label-sm" placeholder="Enter Tear Drop No:" value="${TearDropNo}">
                            </div>
                        </div>
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-parameter-name" class="form-label label-sm">Parameter Name :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="swal-parameter-name" class="form-control label-sm" placeholder="Enter Parameter Name" value="${parameterName}">
                            </div>
                        </div>
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-InspectionMethod" class="form-label label-sm">Method of Inspection:</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="swal-InspectionMethod" class="form-control label-sm" placeholder="Enter Method of Inspection" value="${MethodOfInspection}">
                            </div>
                        </div>
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-lcl" class="form-label label-sm">Min :</label>
                            </div>
                            <div class="col-8">
                                <input type="text"  id="minInput" class="form-control label-sm" placeholder="Enter MIN" oninput="validateNumberInputEdit(this); validateInputsAndCalculateMeanEdit()"value="${lcl}">
                            </div>
                        </div>
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-ucl"  class="form-label label-sm">Max :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="maxInput" class="form-control label-sm" placeholder="Enter MAX" oninput="validateNumberInputEdit(this); validateInputsAndCalculateMeanEdit()" value="${ucl}">
                            </div>
                        </div>
                        
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-mean" class="form-label label-sm">Mean :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="meanInput" class="form-control label-sm" disabled placeholder="Mean" value="${mean}">
                            </div>
                        </div>
                    </div>`,
			focusConfirm: false,
			showCancelButton: true,
			confirmButtonText: "Save Changes",
			cancelButtonText: "Cancel",
			preConfirm: () => {
				return {
					teardropNo: document.getElementById("swal-TearDropNo").value,
					parameterName: document.getElementById("swal-parameter-name").value,
					methodofInspection: document.getElementById("swal-InspectionMethod")
						.value,
					ucl: document.getElementById("minInput").value,
					lcl: document.getElementById("maxInput").value,
					mean: document.getElementById("meanInput").value,
				};
			},
			customClass: {
				title: "swal-title-sm",
			},
		}).then((result) => {
			if (result.isConfirmed) {
				const {
					teardropNo,
					parameterName,
					methodofInspection,
					ucl,
					lcl,
					mean,
				} = result.value;

				$.ajax({
					url: `/edit-parameter/${parameterId}/`,
					type: "POST",
					data: {
						tear_drop_no: teardropNo,
						parameter_name: parameterName,
						methodInspection: methodofInspection,
						ucl: ucl,
						lcl: lcl,
						mean: mean,
					},
					headers: {
						"X-CSRFToken": csrftoken,
					},
					success: function (response) {
						Swal.fire("Success", response.message, "success").then(() =>
							location.reload()
						);
					},
					error: function (xhr, status, error) {
						Swal.fire("Error", `Failed to update parameter: ${error}`, "error");
					},
				});
			} else if (result.isDismissed) {
				console.log("Edit canceled");
			}
		});
	} else if (parameterType === "Lab") {
		ucl = document.getElementById(`ucl-${parameterId}`).value;
		lcl = document.getElementById(`lcl-${parameterId}`).value;
		mean = document.getElementById(`mean-${parameterId}`).value;

		Swal.fire({
			title: "Edit Machine Parameter",
			html: `<div class="container">
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-TearDropNo" class="form-label label-sm">Tear Drop No :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="swal-TearDropNo" class="form-control label-sm" placeholder="Enter Tear Drop No:" value="${TearDropNo}">
                            </div>
                        </div>
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-parameter-name" class="form-label label-sm">Parameter Name :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="swal-parameter-name" class="form-control label-sm" placeholder="Enter Parameter Name" value="${parameterName}">
                            </div>
                        </div>
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-InspectionMethod" class="form-label label-sm">Method of Inspection:</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="swal-InspectionMethod" class="form-control label-sm" placeholder="Enter Method of Inspection" value="${MethodOfInspection}">
                            </div>
                        </div>
                         <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-lcl" class="form-label label-sm">Min :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="minInput" class="form-control label-sm" placeholder="Enter MIN" oninput="validateNumberInputEdit(this); validateInputsAndCalculateMeanEdit()" value="${lcl}">
                            </div>
                        </div>
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-ucl" class="form-label label-sm">Max :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="maxInput"  class="form-control label-sm" placeholder="Enter MAX" oninput="validateNumberInputEdit(this); validateInputsAndCalculateMeanEdit()"  value="${ucl}">
                            </div>
                        </div>
                       
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-mean" class="form-label label-sm">Mean :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="meanInput"  class="form-control label-sm" disabled placeholder="Mean" value="${mean}">
                            </div>
                        </div>
                    </div>`,
			focusConfirm: false,
			showCancelButton: true,
			confirmButtonText: "Save Changes",
			cancelButtonText: "Cancel",
			preConfirm: () => {
				return {
					teardropNo: document.getElementById("swal-TearDropNo").value,
					parameterName: document.getElementById("swal-parameter-name").value,
					methodofInspection: document.getElementById("swal-InspectionMethod")
						.value,
					ucl: document.getElementById("maxInput").value,
					lcl: document.getElementById("minInput").value,
					mean: document.getElementById("meanInput").value,
				};
			},
			customClass: {
				title: "swal-title-sm",
			},
		}).then((result) => {
			if (result.isConfirmed) {
				const {
					teardropNo,
					parameterName,
					methodofInspection,
					ucl,
					lcl,
					mean,
				} = result.value;

				$.ajax({
					url: `/edit-parameter/${parameterId}/`,
					type: "POST",
					data: {
						tear_drop_no: teardropNo,
						parameter_name: parameterName,
						methodInspection: MethodOfInspection,
						ucl: ucl,
						lcl: lcl,
						mean: mean,
					},
					headers: {
						"X-CSRFToken": csrftoken,
					},
					success: function (response) {
						Swal.fire("Success", response.message, "success").then(() =>
							location.reload()
						);
					},
					error: function (xhr, status, error) {
						Swal.fire("Error", `Failed to update parameter: ${error}`, "error");
					},
				});
			} else if (result.isDismissed) {
				console.log("Edit canceled");
			}
		});
	} else if (parameterType === "Visual") {
		manualStatus = document.getElementById(
			`manual-status-${parameterId}`
		).value;

		Swal.fire({
			title: "Edit Manual Parameter",
			html: `<div class="container">
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-TearDropNo" class="form-label label-sm">Tear Drop No :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="swal-TearDropNo" class="form-control label-sm" placeholder="Enter Tear Drop No:" value="${TearDropNo}">
                            </div>
                        </div>
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-parameter-name" class="form-label label-sm">Parameter Name :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="swal-parameter-name" class="form-control label-sm" placeholder="Enter Parameter Name" value="${parameterName}">
                            </div>
                        </div>
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-InspectionMethod" class="form-label label-sm">Method of Inspection:</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="swal-InspectionMethod" class="form-control label-sm" placeholder="Enter Method of Inspection" value="${MethodOfInspection}">
                            </div>
                        </div>
                        <div class="row mb-3 align-items-center">
                            <div class="col-4 text-end">
                                <label for="swal-manual-status" class="form-label label-sm">Manual Status :</label>
                            </div>
                            <div class="col-8">
                                <input type="text" id="swal-manual-status" class="form-control label-sm" placeholder="Enter Manual Status" value="${manualStatus}">
                            </div>
                        </div>
                    </div>`,
			focusConfirm: false,
			showCancelButton: true,
			confirmButtonText: "Save Changes",
			cancelButtonText: "Cancel",
			preConfirm: () => {
				return {
					teardropNo: document.getElementById("swal-TearDropNo").value,
					parameterName: document.getElementById("swal-parameter-name").value,
					methodofInspection: document.getElementById("swal-InspectionMethod")
						.value,
					manualStatus: document.getElementById("swal-manual-status").value,
				};
			},
			customClass: {
				title: "swal-title-sm",
			},
		}).then((result) => {
			if (result.isConfirmed) {
				const { teardropNo, parameterName, methodofInspection, manualStatus } =
					result.value;

				$.ajax({
					url: `/edit-parameter/${parameterId}/`,
					type: "POST",
					data: {
						tear_drop_no: teardropNo,
						parameter_name: parameterName,
						methodInspection: MethodOfInspection,
						manualStatus: manualStatus,
					},
					headers: {
						"X-CSRFToken": csrftoken,
					},
					success: function (response) {
						Swal.fire("Success", response.message, "success").then(() =>
							location.reload()
						);
					},
					error: function (xhr, status, error) {
						Swal.fire("Error", `Failed to update parameter: ${error}`, "error");
					},
				});
			} else if (result.isDismissed) {
				console.log("Edit canceled");
			}
		});
	} else {
		console.error("Unknown process type:", parameterType);
		Swal.fire("Error", "Unknown process type.", "error");
	}
}
function validateNumberInputEdit(input) {
	let value = input.value.replace(/[^0-9.-]/g, ""); // Allow only numbers, dot, and negative sign

	// Ensure only one decimal point exists
	const parts = value.split(".");
	if (parts.length > 2) {
		value = parts[0] + "." + parts.slice(1).join("");
	}

	// Remove multiple negative signs
	if (value.indexOf("-") > 0) {
		value = value.replace("-", "");
	}
	if (value.startsWith("-") && value.length > 1) {
		value = "-" + value.replace(/-/g, "");
	}

	input.value = value;
}

function validateInputsAndCalculateMeanEdit() {
	const uclInput = document.getElementById("maxInput");
	const lclInput = document.getElementById("minInput");
	const meanInput = document.getElementById("meanInput");

	const ucl = parseFloat(uclInput.value);
	const lcl = parseFloat(lclInput.value);

	// Validate and update the Mean field
	if (!isNaN(ucl) && !isNaN(lcl)) {
		if (ucl < lcl) {
			// Show an error if UCL is less than LCL
			Swal.fire({
				icon: "error",
				title: "Oops...",
				text: "UCL should be greater than or equal to LCL.",
			});

			// Clear the inputs to indicate invalid data
			uclInput.value = "";
			lclInput.value = "";
			meanInput.value = "";
		} else {
			// Calculate the mean if UCL and LCL are valid
			meanInput.value = ((ucl + lcl) / 2).toFixed(2);
		}
	} else {
		// Clear the mean if inputs are invalid
		meanInput.value = "";
	}
}

function deleteParameter(parameterId) {
	Swal.fire({
		title: "Are you sure?",
		text: "You won't be able to revert this!",
		icon: "warning",
		showCancelButton: true,
		confirmButtonColor: "#d33",
		cancelButtonColor: "#3085d6",
		confirmButtonText: "Yes, delete it!",
	}).then((result) => {
		if (result.isConfirmed) {
			$.ajax({
				url: `/delete-parameter/${parameterId}/`,
				type: "POST",
				data: {
					csrfmiddlewaretoken: "{{ csrf_token }}",
				},
				headers: {
					"X-CSRFToken": csrftoken,
				},
				success: function (response) {
					Swal.fire("Deleted!", "Your parameter has been deleted.", "success");
					// Optionally, remove the deleted parameter from the DOM
					$(`#parameter-${parameterId}`).remove();
				},
				error: function (xhr, status, error) {
					Swal.fire("Error", "Failed to delete parameter", "error");
				},
			});
		}
	});
}
