const csrftoken = document.getElementById("csrfTokenForFi").value;

function validateInputFor(inputId) {
	const input = document.getElementById(inputId);
	input.value = input.value.replace(/[^0-9]/g, "");
}

document.addEventListener("DOMContentLoaded", function () {
	document
		.getElementById("addSingleProcessBtn")
		.addEventListener("click", addSingleProcess);
});

document.addEventListener("DOMContentLoaded", function () {
	const editButtons = document.querySelectorAll(".edit-process-btn");

	editButtons.forEach((button) => {
		button.addEventListener("click", function () {
			const processId = this.getAttribute("data-process-id");
			editProcess(processId);
		});
	});
});

document.addEventListener("DOMContentLoaded", function () {
	const addProcessButtons = document.querySelectorAll(".add-process-btn");

	addProcessButtons.forEach((button) => {
		button.addEventListener("click", function () {
			const processflowId = this.getAttribute("data-processflow-id");
			addProcess(processflowId);
		});
	});
});

function editProcess(processId) {
	// Get the existing values
	const currentProcessName = document.getElementById(
		`process-name-${processId}`
	).value;
	const currentComponentNo = document.getElementById(
		`process-component-${processId}`
	).value;

	// Use SweetAlert to ask for new values
	Swal.fire({
		title: "Edit Process Details",
		html: `<div class="container">
                    <div class="row mb-3 align-items-center">
                        <div class="col-4 text-end">
                            <label for="swal-process-name" class="form-label label-sm">Operation Name:</label>
                        </div>
                        <div class="col-8">
                            <input type="text" id="swal-process-name" class="form-control label-sm" placeholder="Enter Process Name" value="${currentProcessName}">
                        </div>
                    </div>
                    <div class="row mb-3 align-items-center">
                        <div class="col-4 text-end"> 
                            <label for="swal-component-no" class="form-label label-sm">Drawing Part Number:</label>
                        </div>
                        <div class="col-8">
                            <input type="text" id="swal-component-no" class="form-control label-sm" placeholder="Enter Component Number" value="${currentComponentNo}">
                        </div>
                    </div>
                </div>
                `,
		focusConfirm: false,
		showCancelButton: true,
		confirmButtonText: "Save Changes",
		cancelButtonText: "Cancel",
		preConfirm: () => {
			return {
				processName: document.getElementById("swal-process-name").value,
				componentNumber: document.getElementById("swal-component-no").value,
			};
		},
		customClass: {
			title: "swal-title-sm", // Custom class for smaller title font size
		},
	}).then((result) => {
		if (result.isConfirmed) {
			const { processName, componentNumber } = result.value;

			$.ajax({
				url: `/edit-process/${processId}/`,
				type: "POST",
				data: {
					process_name: processName,
					component_number: componentNumber,
					csrfmiddlewaretoken: csrftoken,
				},
				success: function (response) {
					Swal.fire("Success", response.message, "success").then(() =>
						location.reload()
					);
				},
				error: function (xhr, status, error) {
					Swal.fire("Error", `Failed to update process: ${error}`, "error");
				},
			});
		} else if (result.isDismissed) {
		}
	});
}

function addProcess() {
	// Show SweetAlert with input fields for new process details
	Swal.fire({
		title: "Add New Parameter",
		html: `
           <div class="row">
                <div class="col-md-12">
                    <div class="form-group">
                        <input type="text" class="form-control" name="" placeholder="Enter Tear Drop No">
                    </div>
                    <div class="form-group">
                       <input type="text" class="form-control" name="" placeholder="Enter Parameter Name">
                    </div>
                    <div class="form-group">
                       <input type="text" class="form-control" name="" placeholder="Enter Method of Inspection:">
                    </div>
                    <div class="form-group">
                        <select id="NewQcCheckBox" class="form-control swal2-input slim-select" onchange="handleCheckboxChanges()">
                            <option value="" disabled selected>Inspection Type</option>
                            <option value="ShopFloor">ShopFloor</option>
                            <option value="Lab">Lab</option>
                            <option value="Visual">Visual</option>
                        </select>
                    </div>
                    <div class="form-group" id="NewExtraInputs"></div>
                </div>
            </div>


         `,
		focusConfirm: false,
		showCancelButton: true,
		confirmButtonText: "Add Process",
		preConfirm: () => {
			// Gather input values
			const processName = document.getElementById("process_name").value;
			const processType = document.getElementById("process_type").value;
			const ucl = document.getElementById("ucl").value;
			const lcl = document.getElementById("lcl").value;
			const mean = document.getElementById("mean").value;

			// Simple validation
			if (!processName || !processType || !ucl || !lcl || !mean) {
				Swal.showValidationMessage("Please enter all fields");
				return;
			}

			// Return gathered data
			return {
				process_name: processName,
				process_type: processType,
				ucl,
				lcl,
				mean,
			};
		},
	}).then((result) => {
		if (result.isConfirmed) {
			const processData = result.value;

			// Send data to the backend using AJAX
			$.ajax({
				url: "/add-process/", // Adjust the URL based on your Django view URL
				type: "POST",
				data: JSON.stringify(processData),
				contentType: "application/json",
				success: function (response) {
					Swal.fire("Success", "New process added!", "success");
					// Optionally, refresh the list or update the UI to reflect the new process
				},
				error: function () {
					Swal.fire("Error", "Failed to add process", "error");
				},
			});
		}
	});
}

function handleCheckboxChanges() {
	const selectBox = document.getElementById("NewQcCheckBox");
	const selectedType = selectBox.value;
	const extraContainer = document.getElementById("NewExtraInputs");

	extraContainer.innerHTML = ""; // Clear existing fields

	if (selectedType === "ShopFloor" || selectedType === "Lab") {
		extraContainer.innerHTML = `
            <div class="row">
                <div class="col-lg-4">
                    <label class="form-label font-weight-bold">Min:</label>
                    <input type="text" class="form-control" name="NewExtraLcl[]" id="minInput" placeholder="Enter MIN" oninput="validateNumberInputEdit(this); validateInputsAndCalculateMeanEdit()">
                </div>
                <div class="col-lg-4">
                    <label class="form-label font-weight-bold">Max:</label>
                    <input type="text" class="form-control" name="NewExtraUcl[]" id="maxInput" placeholder="Enter MAX" oninput="validateNumberInputEdit(this); validateInputsAndCalculateMeanEdit()">
                </div>
                <div class="col-lg-4">
                    <label class="form-label font-weight-bold">Mean:</label>
                    <input type="text" class="form-control" name="NewExtraMean[]" id="meanInput" readonly>
                </div>
            </div>

        `;
	} else if (selectedType === "Visual") {
		extraContainer.innerHTML = `
            <div class="row">
                <div class="col-lg-12">
                    <label class="form-label font-weight-bold">Manual Status:</label>
                    <input type="text" class="form-control" name="NewExtraManualStatus[]" value="Not Ok" disabled>
                </div>
            </div>
        `;
	}
}

let processAdded = false;

function addSingleProcess() {
	if (processAdded) {
		Swal.fire({
			title: "Error",
			text: "You can add only one process.",
			icon: "error",
			confirmButtonText: "OK",
		});
		return;
	}

	const container = document.getElementById("process-container");
	const newRow = document.createElement("div");
	newRow.classList.add("col", "input-row", "mb-3");
	newRow.style.padding = "20px";
	newRow.style.margin = "20px 0";
	newRow.style.backgroundColor = "#fff";
	newRow.style.borderRadius = "8px";
	newRow.style.boxShadow =
		"rgba(50, 50, 93, 0.25) 0px 13px 27px -5px, rgba(172, 200, 219, 0.911) 0px 8px 16px -8px";
	newRow.style.border = "1px solid #ddd";

	newRow.innerHTML = `
        <div class="row mb-3">
            <div class="col-lg-4">
                <label class="form-label font-weight-bold">Operation Name :</label>
                <select class="form-control" name="NewOperationname">
                    <option value="">Select Operation</option>
                    <option value="CHILD PART">CHILD PART</option>
                    <option value="FINISHED PARTS">FINISHED PARTS</option>
                </select>
            </div>
            <div class="col-lg-4">
                <label class="form-label font-weight-bold">Drawing Part Number :</label>
                <input type="text" class="form-control" name="Newdrawingno" placeholder="Drawing Part Number">
            </div>
            <div class="col-lg-2 justify-content-center">
                <label class="form-label font-weight-bold ml-5">QC Sheet</label>
                <div class="custom-checkbox-container ml-5 mt-2">
                    <input type="checkbox" name="NewqcCheckbox" id="NewQcCheckBox" class="custom-checkbox">
                    <label for="NewQcCheckBox" class="custom-checkbox-label"></label>
                </div>
            </div>
            <div class="col-2">
                <button type="button" class="btn btn-success add-button">Add</button>
                <button type="button" class="btn btn-danger ml-2 delete-process">
                    <i class="fas fa-trash-alt"></i>
                </button>
            </div>
        </div>
        <div id="extra-inputs-container" class="extra-inputs-container mt-2"></div>
    `;

	container.appendChild(newRow);
	processAdded = true;

	document.getElementById("submit-container").style.display = "block";

	const deleteBtn = newRow.querySelector(".delete-process");
	const addParamBtn = newRow.querySelector(".add-button");
	const qcCheckbox = newRow.querySelector('input[name="NewqcCheckbox"]');

	deleteBtn.addEventListener("click", function () {
		deleteProcess(this);
	});

	addParamBtn.addEventListener("click", function () {
		addParameters();
	});

	qcCheckbox.addEventListener("change", function () {
		handleCheckboxChange();
	});
}

function deleteProcess(button) {
	const processContainer = button.closest(".input-row");
	processContainer.remove();
	processAdded = false;
	document.getElementById("submit-container").style.display = "none";
}

function addParameters() {
	addParameterFields(); // No need to check checkbox again here.
}

function handleCheckboxChange() {
	const qcCheckbox = document.querySelector('input[name="NewqcCheckbox"]');
	const extraContainer = document.getElementById("extra-inputs-container");

	// Only clear and add ONE initial row when checkbox is checked
	extraContainer.innerHTML = "";

	if (qcCheckbox && qcCheckbox.checked) {
		addParameterFields();
	}
}

function addParameterFields() {
	const extraContainer = document.getElementById("extra-inputs-container");

	const extraRow = document.createElement("div");
	extraRow.classList.add(
		"row",
		"align-items-center",
		"input-row1",
		"mb-3",
		"pl-3",
		"mt-3"
	);

	extraRow.innerHTML = `
        <div class="col-lg-2">
            <label class="form-label font-weight-bold">Tear Drop No:</label>
            <input type="text" class="form-control" name="NewTeardropno[]" placeholder="Enter Tear Drop No">
        </div>
        <div class="col-lg-3">
            <label class="form-label font-weight-bold">Parameter Name :</label>
            <input type="text" class="form-control" name="Newparametername[]" placeholder="Enter Parameter Name">
        </div>
        <div class="col-lg-3">
            <label class="form-label font-weight-bold">Method of Inspection:</label>
            <input type="text" class="form-control" name="Newmethodofinspection[]" placeholder="Enter Method of Inspection">
        </div>
        <div class="col-lg-2">
            <label class="form-label font-weight-bold">Type</label>
            <select name="NewInspectionType[]" class="form-control inspection-type">
                <option value="" disabled selected>Select Type</option>
                <option value="ShopFloor">ShopFloor</option>
                <option value="Lab">Lab</option>
                <option value="Visual">Visual</option>
            </select>
        </div>
        <div class="col-lg-2 mt-4">
            <button type="button" class="btn btn-danger delete-param">
                <i class="fas fa-trash-alt"></i>
            </button>
        </div>
        <div class="col-lg-12">
            <div class="parameter-fields-container"></div>
        </div>
    `;

	// Append and scope events correctly
	extraContainer.appendChild(extraRow);

	// Attach delete event for this specific row
	const deleteParamBtn = extraRow.querySelector(".delete-param");
	deleteParamBtn.addEventListener("click", function () {
		extraRow.remove(); // Correctly removes only the clicked row
	});

	const inspectionTypeSelect = extraRow.querySelector(".inspection-type");
	inspectionTypeSelect.addEventListener("change", function () {
		updateParameterFields(this);
	});
}
function updateParameterFields(selectElement) {
	const container = selectElement
		.closest(".input-row1")
		.querySelector(".parameter-fields-container");
	const type = selectElement.value;
	container.innerHTML = "";

	if (type === "ShopFloor" || type === "Lab") {
		container.innerHTML = `
            <div class="row align-items-center mt-2">
                <div class="col-lg-2">
                    <label class="form-label font-weight-bold">USL:</label>
                    <input type="text" class="form-control" name="Newucl[]" placeholder="Enter Max">
                </div>
                <div class="col-lg-2">
                    <label class="form-label font-weight-bold">LSL:</label>
                    <input type="text" class="form-control" name="Newlcl[]" placeholder="Enter Min">
                </div>
                <div class="col-lg-2">
                    <label class="form-label font-weight-bold">Mean:</label>
                    <input type="text" class="form-control" name="Newmean[]" readonly>
                </div>
                <div class="col-lg-2">
                    <label class="form-label font-weight-bold">Critical Parameter:</label><br>
                    <input type="checkbox" class="form-check-input mt-2 critical-checkbox">
                    <input type="hidden" name="NewExtraCritical[]" value="off">
                </div>
                <div class="col-lg-3 critical-select-container" style="display:none;">
                    <label class="form-label font-weight-bold">Critical Type:</label>
                    <select name="NewExtraCriticalType[]" class="form-control">
                        <option value="">Select</option>
                        <option value="S">S</option>
                        <option value="C">C</option>
                        <option value="M">M</option>
                    </select>
                </div>
            </div>
        `;
	} else if (type === "Visual") {
		container.innerHTML = `
            <div class="row align-items-center mt-2">
                <div class="col-lg-2">
                    <label class="form-label font-weight-bold">Manual Status:</label>
                    <input type="text" class="form-control" name="NewmanualStatus[]" value="Not Ok" disabled>
                </div>
            </div>
        `;
	}

	// 🧠 Now bind the critical checkbox toggle here
	const checkbox = container.querySelector(".critical-checkbox");
	if (checkbox) {
		checkbox.addEventListener("change", function () {
			toggleCriticalSelect(this);
		});
	}
}

function toggleCriticalSelect(checkbox) {
	const hiddenInput = checkbox.nextElementSibling;
	const selectContainer = checkbox
		.closest(".row")
		.querySelector(".critical-select-container");

	if (checkbox.checked) {
		hiddenInput.value = "on";
		if (selectContainer) selectContainer.style.display = "block";
	} else {
		hiddenInput.value = "off";
		if (selectContainer) selectContainer.style.display = "none";
	}
}

// Function to delete the selected row
function deleteParameterFields(button) {
	const paramRow = button.closest(".input-row1");
	if (paramRow) {
		paramRow.remove();
	}
}

function removeRow(button) {
	const row = button.parentElement.parentElement;
	row.remove();
}

document.addEventListener("input", function (event) {
	// Check if the input is for UCL or LCL
	if (event.target.matches('input[name="Newucl[]"], input[name="Newlcl[]"]')) {
		const row = event.target.closest(".row"); // Adjusted to locate the closest row container

		// Select UCL, LCL, and Mean inputs within the same row
		const uclInput = row.querySelector('input[name="Newucl[]"]');
		const lclInput = row.querySelector('input[name="Newlcl[]"]');
		const meanInput = row.querySelector('input[name="Newmean[]"]');

		const uclValue = parseFloat(uclInput.value);
		const lclValue = parseFloat(lclInput.value);

		// Validate input values
		if (isNaN(uclValue) || isNaN(lclValue)) {
			meanInput.value = ""; // Clear mean if inputs are invalid
			return;
		}

		// Check if LCL is greater than or equal to UCL
		if (lclValue >= uclValue) {
			meanInput.value = ""; // Clear mean
			Swal.fire({
				icon: "error",
				title: "Invalid Input",
				text: "LCL value must be less than UCL value!",
				confirmButtonText: "OK",
			});

			// Clear the invalid input field
			if (event.target === lclInput) {
				lclInput.value = "";
			} else {
				uclInput.value = "";
			}
		} else {
			// Calculate the mean if inputs are valid
			const meanValue = (uclValue + lclValue) / 2;
			meanInput.value = meanValue.toFixed(2);
		}
	}
});

// Allow only numeric values in the input fields (for UCL and LCL)
document.addEventListener("input", function (event) {
	if (event.target.matches('input[name="Newucl[]"], input[name="Newlcl[]"]')) {
		// Remove any non-numeric characters except for the decimal point
		event.target.value = event.target.value.replace(/[^0-9.]/g, "");
	}
});
