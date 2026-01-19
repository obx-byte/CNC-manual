const csrftoken = document.getElementById("csrfTokenForSubmit").value;

var PlantCode = document.getElementById("plantCodeInput").value;

let ProcessCount = 0;
let isSapFetched = false;

$(document).ready(function () {
    // Bootstrap tooltips
    const tooltipTriggerList = [].slice.call(
        document.querySelectorAll('[data-bs-toggle="tooltip"]')
    );
    tooltipTriggerList.forEach((el) => new bootstrap.Tooltip(el));

    // SAP fetch button
    $("#GetSapData").on("click", fetchProcessesFromSAP);

    // Manual add operation button
    $("#addProcessBtn").on("click", addManualProcess);
});

function fetchProcessesFromSAP() {
    if (isSapFetched) {
        Swal.fire("Already fetched", "SAP data already loaded", "info");
        return;
    }

    const sapMaterialCode = $("#sap_job_number").val();
    if (!sapMaterialCode) {
        Swal.fire("Required", "Enter SAP Material Code", "warning");
        return;
    }

    $.ajax({
        url: "/get_process_machine_data/",
        type: "POST",
        data: {
            sapMaterialCode: sapMaterialCode,
            plantCode: PlantCode,
        },
        headers: { "X-CSRFToken": csrftoken },
        dataType: "json",
        success: function (response) {
            if (response.error) {
                Swal.fire("Error", response.error, "error");
                return;
            }

            isSapFetched = true;

            // RESET layout ONLY for SAP
            addProcessesFromBackend(response.machine_data, true);
        },
        error: function () {
            Swal.fire("Error", "SAP fetch failed", "error");
        },
    });
}

function addManualProcess() {
    const manualProcess = [
        {
            process_name: `Operation ${ProcessCount + 1}`,
            description: "",
        },
    ];

    // APPEND only
    addProcessesFromBackend(manualProcess, false);
}

function addProcessesFromBackend(response, reset = false) {
    const container = document.getElementById("input-container");

    // 🔴 Reset ONLY for SAP
    if (reset) {
        container.innerHTML = "";
        ProcessCount = 0;
    }

    // 🔵 Reuse existing nav & tabContent
    let nav = document.getElementById("processTabs");
    let tabContent = document.getElementById("processTabContent");

    if (!nav) {
        nav = document.createElement("ul");
        nav.className = "nav nav-pills mb-3";
        nav.id = "processTabs";
        nav.role = "tablist";
        container.appendChild(nav);
    }

    if (!tabContent) {
        tabContent = document.createElement("div");
        tabContent.className = "tab-content";
        tabContent.id = "processTabContent";
        container.appendChild(tabContent);
    }

    response.forEach((process) => {
        ProcessCount++;
        const partIndex = ProcessCount;
        const processId = `process-${partIndex}`;

        const isFirst = nav.children.length === 0;

        /* ---------- TAB BUTTON (UNCHANGED) ---------- */
        const navItem = document.createElement("li");
        navItem.className = "nav-item";
        navItem.role = "presentation";
        navItem.innerHTML = `
            <button class="nav-link ${isFirst ? "active" : ""}"
                id="${processId}-tab"
                data-bs-toggle="pill"
                data-bs-target="#${processId}"
                type="button"
                role="tab"
                aria-controls="${processId}"
                aria-selected="${isFirst}">
                ${process.process_name}
            </button>
        `;
        nav.appendChild(navItem);

        navItem.style.marginRight = "10px";

        const navButton = navItem.querySelector("button");
        navButton.style.borderRadius = "20px";
        navButton.style.padding = "8px 16px";
        navButton.style.fontWeight = "500";
        navButton.style.transition = "all 0.3s ease";
        navButton.style.border = "1px solid #ccc";
        navButton.style.fontSize = "12px";
        navButton.style.color = "#000";
        navButton.style.fontWeight = "bold";
        navButton.style.marginTop = "10px";

        /* ---------- TAB CONTENT (100% ORIGINAL HTML) ---------- */
        const tabPane = document.createElement("div");
        tabPane.className = `tab-pane fade ${isFirst ? "show active" : ""}`;
        tabPane.id = processId;
        tabPane.role = "tabpanel";
        tabPane.setAttribute("aria-labelledby", `${processId}-tab`);

        tabPane.style.padding = "20px";
        tabPane.style.margin = "20px 0";
        tabPane.style.backgroundColor = "#fff";
        tabPane.style.borderRadius = "8px";
        tabPane.style.boxShadow =
            "rgba(50, 50, 93, 0.25) 0px 13px 27px -5px, rgba(172, 200, 219, 0.911) 0px 8px 16px -8px";
        tabPane.style.border = "1px solid #ddd";

        tabPane.innerHTML = `
            <div class="row mb-3">
                <div class="col-lg-2 col-md-4 col-12 mb-2">
                    <label for="part_no_${ProcessCount}" class="form-label font-weight-bold">Operation Name: </label>
                    <div class="input-group">
                        <input type="text" class="form-control" id="part_no_${ProcessCount}" name="NewProcessName[]"
                            placeholder="Operation Name" value="${process.process_name}">
                        <input type="hidden" name="existing_id[]" value="">
                    </div>
                </div>

                <div class="col-lg-3 col-md-6 col-12 mb-2">
                    <label for="desc_${ProcessCount}" class="form-label font-weight-bold">Description:</label>
                    <div class="input-group">
                        <input type="text" class="form-control" id="desc_${ProcessCount}" name="NewDescription[]"
                            placeholder="Description" value="${process.description}">
                        <input type="hidden" name="existing_id[]" value="">
                    </div>
                </div>

                <div class="col-lg-2 col-md-6 col-12 mb-2">
                    <label for="component_no_${ProcessCount}" class="form-label font-weight-bold">Drawing Part nos:</label>
                    <div class="input-group">
                        <input type="text" class="form-control" id="component_no_${ProcessCount}" name="NewComponentNo[]" placeholder="Drawing Part no:">
                        <input type="hidden" name="existing_id[]" value="">
                    </div>
                </div>

                <div class="col-lg-3 col-md-4 col-12 mb-2">
                    <div class="d-flex align-items-center ">
                        <div class="form-check me-3">
                            <label for="FiStatus_${ProcessCount}" class="form-label font-weight-bold">100%</label>
                            <input type="hidden" id="FiStatusHidden_${ProcessCount}" name="NewFiStatus[]" value="off">
                            <input type="checkbox" class="form-check-input fi-status-checkbox"
                                id="FiStatus_${ProcessCount}"
                                data-process="${ProcessCount}"
                                name="NewFiStatus[]" value="on">
                        </div>

                        <select class="form-control mt-4 form-select" id="SelectMode_${ProcessCount}" name="OperationMode[]">
                            <option value="">Select Option</option>
                            <option value="Auto">Auto</option>
                            <option selected value="Manual">Manual</option>
                        </select>
                    </div>
                </div>

                <div class="col-lg-2 col-md-4 col-12 d-flex align-items-center mb-2">
                    <div class="row w-100">
                        <div class="col-md-4 col-12 mb-2">
                            <label class="form-label font-weight-bold">QC</label>
                            <div class="custom-checkbox-container">
                                <input type="checkbox"
                                    name="NewQcCheckBox[]"
                                    id="NewQcCheckBox${ProcessCount}"
                                    class="custom-checkbox"
                                    data-index="${ProcessCount}">
                                <label for="NewQcCheckBox${ProcessCount}" class="custom-checkbox-label"></label>
                            </div>
                        </div>

                        <div class="col-md-5 col-12 d-flex mb-2">
                            <button type="button"
                                id="addParameterButton${ProcessCount}"
                                class="btn btn-primary btn-sm my-3 add-parameter"
                                data-index="${ProcessCount}"
                                style="display: none;">
                                Add Parameter
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <div id="NewExtraInputs${ProcessCount}" class="extra-inputs-container"></div>
        `;

        tabContent.appendChild(tabPane);
    });

    /* ---------- FI STATUS LOGIC (UNCHANGED) ---------- */
    document.querySelectorAll(".fi-status-checkbox").forEach((checkbox) => {
        checkbox.addEventListener("change", function () {
            const processCount = checkbox.getAttribute("data-process");
            const hiddenInput = document.getElementById(
                `FiStatusHidden_${processCount}`
            );
            if (hiddenInput) {
                hiddenInput.disabled = checkbox.checked;
            }
        });
    });
}

// Handle QC Checkbox Toggle
document.addEventListener("change", function (e) {
    if (e.target.classList.contains("custom-checkbox")) {
        const idx = e.target.dataset.index;
        const btn = document.querySelector(
            `.add-parameter[data-index="${idx}"]`
        );
        const box = document.getElementById(`NewExtraInputs${idx}`);

        box.innerHTML = "";
        btn.style.display = e.target.checked ? "inline-block" : "none";

        if (e.target.checked) addExtraInputs(idx);
    }
});

// Add Parameter Row
document.addEventListener("click", function (e) {
    if (e.target.classList.contains("add-parameter")) {
        addExtraInputs(e.target.dataset.index);
    }

    if (e.target.closest(".remove-parameter")) {
        const btn = e.target.closest(".remove-parameter");
        const rowId = btn.getAttribute("data-row-id");
        document.getElementById(rowId)?.remove();
    }
});

function addExtraInputs(partIndex) {
    const extraContainer = document.getElementById(
        `NewExtraInputs${partIndex}`
    );
    if (!extraContainer) return;

    const parameterRowIndex = extraContainer.childElementCount + 1;
    const parameterRow = document.createElement("div");
    parameterRow.classList.add(
        "row",
        "align-items-center",
        "mb-3",
        "ml-2",
        "mt-3"
    );
    parameterRow.id = `parameter-row-${partIndex}-${parameterRowIndex}`;
    parameterRow.style.borderBottom = "2px solid #2275e2";

    parameterRow.innerHTML = `
		<div class="col-lg-2">
			<label class="form-label font-weight-bold">Tear Drop No:</label>
			<input type="text" class="form-control" name="NewTearDropNo${partIndex}[]" placeholder="Enter Tear Drop No">
		</div>
		<div class="col-lg-3">
			<label class="form-label font-weight-bold">Parameter Name:</label>
			<input type="text" class="form-control" name="NewparameterName${partIndex}[]" placeholder="Enter Parameter Name">
		</div>
		<div class="col-lg-3">
			<label class="form-label font-weight-bold">Method of Inspection:</label>
			<input type="text" class="form-control" name="NewparameterInspection${partIndex}[]" placeholder="Enter Inspection">
		</div>
		<div class="col-lg-2">
			<label class="form-label font-weight-bold">Inspection Type:</label>
			<select
				id="parameter-type-${partIndex}-${parameterRowIndex}"
				name="NewparameterType${partIndex}[]"
				class="form-control parameter-type"
				data-part-index="${partIndex}"
				data-row-index="${parameterRowIndex}">
				<option value="" disabled selected>Select Type</option>
				<option value="ShopFloor">ShopFloor</option>
				<option value="Lab">Lab</option>
				<option value="Visual">Visual</option>
				<option value="Multigauge">Multigauge</option>
			</select>
		</div>
		<div class="col-lg-1 mt-4">
			<button type="button" class="btn btn-danger remove-parameter"
	data-part-index="${partIndex}" data-row-id="parameter-row-${partIndex}-${parameterRowIndex}">
	<i class="fas fa-trash-alt"></i>
</button>
		</div>
		<div id="specific-parameter-fields-${partIndex}-${parameterRowIndex}" class="col-lg-12 mt-2"></div>
	`;

    const hr = document.createElement("hr");
    parameterRow.appendChild(hr);
    extraContainer.lastElementChild?.scrollIntoView({ behavior: "smooth" });

    extraContainer.appendChild(parameterRow);
}

document.addEventListener("change", function (e) {
    if (e.target.classList.contains("parameter-type")) {
        const partIndex = e.target.getAttribute("data-part-index");
        const rowIndex = e.target.getAttribute("data-row-index");
        handleParameterTypeChange(partIndex, rowIndex);
    }
});

function removeParameterRow(partIndex, parameterRowIndex) {
    const parameterRow = document.getElementById(
        `parameter-row-${partIndex}-${parameterRowIndex}`
    );
    if (parameterRow) parameterRow.remove();
}

function handleParameterTypeChange(partIndex, parameterRowIndex) {
    const typeElement = document.getElementById(
        `parameter-type-${partIndex}-${parameterRowIndex}`
    );
    if (!typeElement) return;

    const parameterType = typeElement.value;
    const specificFieldsContainer = document.getElementById(
        `specific-parameter-fields-${partIndex}-${parameterRowIndex}`
    );
    if (!specificFieldsContainer) return;

    specificFieldsContainer.innerHTML = "";

    const isQuantitative =
        parameterType === "ShopFloor" || parameterType === "Lab";
    const isVisual = parameterType === "Visual";
    const isMultigauge = parameterType === "Multigauge";

    let fieldsHTML = `<div class="row" style="padding-bottom:15px">`;

    if (isQuantitative) {
        fieldsHTML += `
			<div class="col-lg-1">
				<label class="form-label font-weight-bold">LSL:</label>
				<input type="text" id="IdMin-${partIndex}-${parameterRowIndex}" class="form-control lsl-input" name="NewExtraLcl${partIndex}[]" placeholder="Enter LSL">
			</div>
			<div class="col-lg-1">
				<label class="form-label font-weight-bold">USL:</label>
				<input type="text" id="IdMax-${partIndex}-${parameterRowIndex}" class="form-control usl-input" name="NewExtraUcl${partIndex}[]" placeholder="Enter USL">
			</div>
			<div class="col-lg-1">
				<label class="form-label font-weight-bold">Mean:</label>
				<input type="text" class="form-control mean-output" name="NewExtraMean${partIndex}[]" readonly>
			</div>

			<div class="col-md-1">
				<div>
					<label class="form-label mt-2 font-weight-bold">Auto Submit:</label>
				</div>
				<input type="checkbox" id="IsSubmitCheckbox-${partIndex}-${parameterRowIndex}" class="form-check-input mt-2 ml-3 IsSubmitCheckbox" data-part="${partIndex}" data-row="${parameterRowIndex}">
				<input type="hidden" id="IsSubmitHidden-${partIndex}-${parameterRowIndex}" name="IsSubmitHidden${partIndex}[]" value="off">
			</div>

			<div class="col-md-1">
				<div>
					<label class="form-label mt-2 font-weight-bold">QR ID:</label>
				</div>
				<input type="checkbox" id="IsQrcodeCheckbox-${partIndex}-${parameterRowIndex}" class="form-check-input mt-2 ml-3 IsQrcodeCheckbox" data-part="${partIndex}" data-row="${parameterRowIndex}">
				<input type="hidden" id="IsQrcodeHidden-${partIndex}-${parameterRowIndex}" name="IsQrcodeHidden${partIndex}[]" value="off">
			</div>
			<div class="col-lg-2" style="display:none;">
				<label class="form-label font-weight-bold">Manual Status:</label>
				<input type="text" class="form-control" name="NewExtraManualStatus${partIndex}[]" value="Not Ok" disabled>
			</div>


			<div class="col-lg-1">
			<label class="font-weight-bold" for="selectedFrequencies-${partIndex}-${parameterRowIndex}">Frequency:</label>
			<input id="selectedFrequencies-${partIndex}-${parameterRowIndex}" class="form-control" name="selectedFrequencies${partIndex}[]" type="text" readonly required />
			<input type="hidden" id="frequencyCriteria-${partIndex}-${parameterRowIndex}" name="frequencyCriteria${partIndex}[]" />
		</div>

		<div class="col-md-1 mt-2">
			<button type="button" class="btn btn-sm btn-primary mt-4 frequency-btn" data-part="${partIndex}" data-row="${parameterRowIndex}">
				Set Frequency
			</button>
		</div>

		<div class="col-md-2">
			<div>
				<label class="form-label mt-2 font-weight-bold">Critical Parameter:</label>
			</div>
			<input type="checkbox" id="CriticalCheckbox-${partIndex}-${parameterRowIndex}" class="form-check-input mt-2 ml-3 critical-checkbox" data-part="${partIndex}" data-row="${parameterRowIndex}">
			<input type="hidden" id="CriticalHidden-${partIndex}-${parameterRowIndex}" name="NewExtraCritical${partIndex}[]" value="off">
		</div>

		<div class="col-md-2" id="CriticalSelectContainer-${partIndex}-${parameterRowIndex}" style="display: none;">
			<div>
				<label for="CriticalSelect-${partIndex}-${parameterRowIndex}" class="form-label mt-2 font-weight-bold">Critical Parameter Type:</label>
			</div>
			<select id="CriticalSelect-${partIndex}-${parameterRowIndex}" name="NewExtraCriticalType${partIndex}[]" class="form-select form-control mt-2 ml-3">
				<option value="">Select an option</option>
				<option value="S">S</option>
				<option value="C">C</option>
				<option value="M">M</option>
				<option value="F">F</option>
			</select>
		</div>
		`;
    } else if (isVisual) {
        fieldsHTML += `
			<div class="col-lg-1"  style="display:none;">
				<label class="form-label font-weight-bold">LSL:</label>
				<input type="text" id="IdMin-${partIndex}-${parameterRowIndex}" class="form-control lsl-input" name="NewExtraLcl${partIndex}[]" placeholder="Enter LSL">
			</div>
			<div class="col-lg-1"  style="display:none;">
				<label class="form-label font-weight-bold">USL:</label>
				<input type="text" id="IdMax-${partIndex}-${parameterRowIndex}" class="form-control usl-input" name="NewExtraUcl${partIndex}[]" placeholder="Enter USL">
			</div>
			<div class="col-lg-1"  style="display:none;">
				<label class="form-label font-weight-bold">Mean:</label>
				<input type="text" class="form-control mean-output" name="NewExtraMean${partIndex}[]" readonly>
			</div>
			<div class="col-lg-2">
				<label class="form-label font-weight-bold">Manual Status:</label>
				<input type="text" class="form-control" name="NewExtraManualStatus${partIndex}[]" value="Not Ok" disabled>
			</div>


      <div class="col-lg-1">
        <label class="font-weight-bold" for="selectedFrequencies-${partIndex}-${parameterRowIndex}">Frequency:</label>
        <input id="selectedFrequencies-${partIndex}-${parameterRowIndex}" class="form-control" name="selectedFrequencies${partIndex}[]" type="text" readonly required />
        <input type="hidden" id="frequencyCriteria-${partIndex}-${parameterRowIndex}" name="frequencyCriteria${partIndex}[]" />
      </div>

      <div class="col-md-1 mt-2">
        <button type="button" class="btn btn-sm btn-primary mt-4 frequency-btn" data-part="${partIndex}" data-row="${parameterRowIndex}">
          Set Frequency
        </button>
      </div>

				<div class="col-md-2">
          <div>
            <label class="form-label mt-2 font-weight-bold">Auto Submit:</label>
          </div>
          <input type="checkbox" id="IsSubmitCheckbox-${partIndex}-${parameterRowIndex}" class="form-check-input mt-2 ml-3 IsSubmitCheckbox" data-part="${partIndex}" data-row="${parameterRowIndex}">
          <input type="hidden" id="IsSubmitHidden-${partIndex}-${parameterRowIndex}" name="IsSubmitHidden${partIndex}[]" value="off">
			  </div>

        <div class="col-md-2">
          <div>
            <label class="form-label mt-2 font-weight-bold">QR ID:</label>
          </div>
          <input type="checkbox" id="IsQrcodeCheckbox-${partIndex}-${parameterRowIndex}" class="form-check-input mt-2 ml-3 IsQrcodeCheckbox" data-part="${partIndex}" data-row="${parameterRowIndex}">
          <input type="hidden" id="IsQrcodeHidden-${partIndex}-${parameterRowIndex}" name="IsQrcodeHidden${partIndex}[]" value="off">
        </div>

      <div class="col-md-2" style="display:none;">
        <div>
          <label class="form-label mt-2 font-weight-bold">Critical Parameter:</label>
        </div>
        <input type="checkbox" id="CriticalCheckbox-${partIndex}-${parameterRowIndex}" class="form-check-input mt-2 ml-3 critical-checkbox" data-part="${partIndex}" data-row="${parameterRowIndex}">
        <input type="hidden" id="CriticalHidden-${partIndex}-${parameterRowIndex}" name="NewExtraCritical${partIndex}[]" value="off">
      </div>

      <div class="col-md-2" id="CriticalSelectContainer-${partIndex}-${parameterRowIndex}" style="display: none;">
        <div>
          <label for="CriticalSelect-${partIndex}-${parameterRowIndex}" class="form-label mt-2 font-weight-bold">Critical Parameter Type:</label>
        </div>
        <select id="CriticalSelect-${partIndex}-${parameterRowIndex}" name="NewExtraCriticalType${partIndex}[]" class="form-select form-control mt-2 ml-3">
          <option value="">Select an option</option>
          <option value="S">S</option>
          <option value="C">C</option>
          <option value="M">M</option>
          <option value="F">F</option>
        </select>
      </div>

		`;
    } else if (isMultigauge) {
        fieldsHTML += `
		<div class="col-lg-4">
			<label class="form-label font-weight-bold">Enter Probes:</label>
			<textarea id="tagify-${partIndex}-${parameterRowIndex}"
		          name="NewProbeName${partIndex}${parameterRowIndex}"
		          class="form-control New tagify-textarea"
		          placeholder="Type and press Enter..."></textarea>
		</div>

		<div class="col-lg-2 ">
			<label class="form-label font-weight-bold">Specification:</label>
			<input type="text" class="form-control specification-input" id="specification-${partIndex}-${parameterRowIndex}" name="NewSpecificationHidden${partIndex}[]" >
		</div>

		<!-- Optional display -->
		<div class="col-lg-2 mt-4">
			UCL: <span class="text-success font-weight-bold" name="NewAutoMin${partIndex}[]"  id="ucl_display-${partIndex}-${parameterRowIndex}"></span><br>
			LCL: <span class="text-success font-weight-bold" name="NewAutoMax${partIndex}[]"  id="lcl_display-${partIndex}-${parameterRowIndex}"></span>
    	</div>

		<div class="col-lg-2 ">
			<label class="form-label font-weight-bold">Min Value:</label>
			<input type="text" id="IdMin-${partIndex}-${parameterRowIndex}" class="form-control min-input" name="NewManualMin${partIndex}[]" placeholder="Enter Min">
		</div>

		<div class="col-lg-2 " >
			<label class="form-label font-weight-bold">Max Value:</label>
			<input type="text" id="IdMax-${partIndex}-${parameterRowIndex}" class="form-control max-input" name="NewManualMax${partIndex}[]" placeholder="Enter Max">
		</div>

		<div class="col-lg-1"  style="display:none;">
				<label class="form-label font-weight-bold">LSL:</label>
				<input type="text" id="IdMin-${partIndex}-${parameterRowIndex}" class="form-control lsl-input" name="NewExtraLcl${partIndex}[]" placeholder="Enter LSL">
			</div>
			<div class="col-lg-1"  style="display:none;">
				<label class="form-label font-weight-bold">USL:</label>
				<input type="text" id="IdMax-${partIndex}-${parameterRowIndex}" class="form-control usl-input" name="NewExtraUcl${partIndex}[]" placeholder="Enter USL">
			</div>
			<div class="col-lg-1"  style="display:none;">
				<label class="form-label font-weight-bold">Mean:</label>
				<input type="text" class="form-control mean-output" name="NewExtraMean${partIndex}[]" readonly>
			</div>
			<div class="col-lg-2" style="display:none;">
				<label class="form-label font-weight-bold">Manual Status:</label>
				<input type="text" class="form-control" name="NewExtraManualStatus${partIndex}[]" value="Not Ok" disabled>
			</div>

			<div class="col-md-1" style="display:none;">
				<div>
					<label class="form-label mt-2 font-weight-bold">Auto Submit:</label>
				</div>
				<input type="checkbox" id="IsSubmitCheckbox-${partIndex}-${parameterRowIndex}" class="form-check-input mt-2 ml-3 IsSubmitCheckbox" data-part="${partIndex}" data-row="${parameterRowIndex}">
				<input type="hidden" id="IsSubmitHidden-${partIndex}-${parameterRowIndex}" name="IsSubmitHidden${partIndex}[]" value="off">
			</div>

			<div class="col-md-1" style="display:none;">
				<div>
					<label class="form-label mt-2 font-weight-bold">Need QrValue:</label>
				</div>
				<input type="checkbox" id="IsQrcodeCheckbox-${partIndex}-${parameterRowIndex}" class="form-check-input mt-2 ml-3 IsQrcodeCheckbox" data-part="${partIndex}" data-row="${parameterRowIndex}">
				<input type="hidden" id="IsQrcodeHidden-${partIndex}-${parameterRowIndex}" name="IsQrcodeHidden${partIndex}[]" value="off">
			</div>


			<div class="col-lg-1" style="display:none;>
			<label class="font-weight-bold" for="selectedFrequencies-${partIndex}-${parameterRowIndex}">Frequency:</label>
			<input id="selectedFrequencies-${partIndex}-${parameterRowIndex}" class="form-control" name="selectedFrequencies${partIndex}[]" type="text" readonly required />
			<input type="hidden" id="frequencyCriteria-${partIndex}-${parameterRowIndex}" name="frequencyCriteria${partIndex}[]" />
		</div>

		<div class="col-md-1 mt-2" style="display:none;">
			<button type="button" class="btn btn-sm btn-primary mt-4 frequency-btn" data-part="${partIndex}" data-row="${parameterRowIndex}">
				Set Frequency
			</button>
		</div>

		<div class="col-md-2" style="display:none;">
			<div>
				<label class="form-label mt-2 font-weight-bold">Critical Parameter:</label>
			</div>
			<input type="checkbox" id="CriticalCheckbox-${partIndex}-${parameterRowIndex}" class="form-check-input mt-2 ml-3 critical-checkbox" data-part="${partIndex}" data-row="${parameterRowIndex}">
			<input type="hidden" id="CriticalHidden-${partIndex}-${parameterRowIndex}" name="NewExtraCritical${partIndex}[]" value="off">
		</div>

		<div class="col-md-2" id="CriticalSelectContainer-${partIndex}-${parameterRowIndex}" style="display: none;">
			<div>
				<label for="CriticalSelect-${partIndex}-${parameterRowIndex}" class="form-label mt-2 font-weight-bold">Critical Parameter Type:</label>
			</div>
			<select id="CriticalSelect-${partIndex}-${parameterRowIndex}" name="NewExtraCriticalType${partIndex}[]" class="form-select form-control mt-2 ml-3">
				<option value="">Select an option</option>
				<option value="S">S</option>
				<option value="C">C</option>
				<option value="M">M</option>
				<option value="F">F</option>
			</select>
		</div>
		`;
    }

    let specTimer;

    function parseSpecification(input) {
        let nominal, tol, ucl, lcl;
        input = input.trim().toLowerCase();

        if (input.includes("±") || input.includes("+-")) {
            let parts = input.replace("±", "+-").split("+-");
            nominal = parseFloat(parts[0]);
            tol = parseFloat(parts[1]);
            ucl = nominal + tol;
            lcl = nominal - tol;
        } else if (input.includes(",")) {
            let parts = input.split(",").map((p) => parseFloat(p.trim()));
            if (parts.length === 2) {
                ucl = parts[0];
                lcl = parts[1];
                nominal = (ucl + lcl) / 2;
                tol = (ucl - lcl) / 2;
            }
        } else {
            nominal = parseFloat(input);
            ucl = lcl = nominal;
            tol = 0;
        }

        return { nominal, tol, ucl, lcl };
    }

    function formatTo3Decimals(num) {
        if (num == null || isNaN(num)) return "";
        return parseFloat(num.toFixed(3));
    }

    document.addEventListener("input", function (e) {
        if (e.target.classList.contains("specification-input")) {
            clearTimeout(specTimer);
            specTimer = setTimeout(() => {
                const value = e.target.value;
                const result = parseSpecification(value);

                // Extract partIndex & parameterRowIndex from the input's ID
                const match = e.target.id.match(/specification-(\d+)-(\d+)/);
                if (!match) return;
                const partIndex = match[1];
                const parameterRowIndex = match[2];

                // Show rounded values (3 decimals)
                document.getElementById(
                    `ucl_display-${partIndex}-${parameterRowIndex}`
                ).textContent = formatTo3Decimals(result.ucl);

                document.getElementById(
                    `lcl_display-${partIndex}-${parameterRowIndex}`
                ).textContent = formatTo3Decimals(result.lcl);
            }, 3000);
        }
    });

    setTimeout(() => {
        const id = `tagify-${partIndex}-${parameterRowIndex}`;
        const textarea = document.getElementById(id);
        if (!textarea) return;

        const MAX = 10; // P1..P10

        const tagify = new Tagify(textarea, {
            mode: "textarea",
            delimiters: ",|\n",
            trim: true,
            maxTags: MAX,
            enforceWhitelist: false, // 🚫 do not enforce whitelist (no dropdown)
            duplicates: false,
            placeholder: "Type P1, then P2, P3 in order...",
            transformTag(tagData) {
                tagData.value = String(tagData.value).toUpperCase();
            },
            validate(tagData) {
                const value = String(tagData.value).toUpperCase();
                const expected = `P${tagify.value.length + 1}`;
                return value === expected; // ✅ only allow exact next tag
            },
            dropdown: { enabled: 0 }, // 🚫 disable dropdown completely
        });

        // Start with P1 automatically
        tagify.addTags(["P1"]);

        // Prevent removing anything except the last tag (to keep sequence intact)
        tagify.on("beforeRemoveTag", (e) => {
            const lastIndex = tagify.value.length - 1;
            if (e.detail.index !== lastIndex) {
                e.preventDefault();
            }
        });
    }, 0);

    fieldsHTML += `</div>`;
    specificFieldsContainer.innerHTML = fieldsHTML;

    // Attach event listeners
    const container = specificFieldsContainer;

    function debounce(func, delay) {
        let timeout;
        return function (...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(this, args), delay);
        };
    }

    const debouncedCalculateMean = debounce(
        () => calculateMean(partIndex),
        1000
    );

    container.querySelectorAll(".lsl-input, .usl-input").forEach((input) => {
        input.addEventListener("input", () => {
            validateNumberInput(input);
            debouncedCalculateMean();
        });
    });

    container
        .querySelector(".frequency-btn")
        ?.addEventListener("click", (e) => {
            const part = e.currentTarget.dataset.part;
            const row = e.currentTarget.dataset.row;
            generateFrequencySeries(part, row);
        });

    const Criticalcheckbox = container.querySelector(".critical-checkbox");
    if (Criticalcheckbox) {
        Criticalcheckbox.addEventListener("change", (e) => {
            const part = e.currentTarget.dataset.part;
            const row = e.currentTarget.dataset.row;
            updateValueForCritical(Criticalcheckbox, part, row);
            toggleCriticalSelect(part, row);
        });
    }

    const IsSubmitcheckbox = container.querySelector(".IsSubmitCheckbox");
    if (IsSubmitcheckbox) {
        IsSubmitcheckbox.addEventListener("change", (e) => {
            const part = e.currentTarget.dataset.part;
            const row = e.currentTarget.dataset.row;
            updateValueForSubmit(e.currentTarget, part, row);

            // If Submit is checked, turn off Qrcode
            if (e.currentTarget.checked) {
                const qrcodeCheckbox = document.getElementById(
                    `IsQrcodeCheckbox-${part}-${row}`
                );
                if (qrcodeCheckbox) {
                    qrcodeCheckbox.checked = false;
                    updateValueForQrcode(qrcodeCheckbox, part, row);
                }
            }
        });
    }

    const IsQrcodeCheckbox = container.querySelector(".IsQrcodeCheckbox");
    if (IsQrcodeCheckbox) {
        IsQrcodeCheckbox.addEventListener("change", (e) => {
            const part = e.currentTarget.dataset.part;
            const row = e.currentTarget.dataset.row;
            updateValueForQrcode(e.currentTarget, part, row);

            // If Qrcode is checked, turn off Submit
            if (e.currentTarget.checked) {
                const submitCheckbox = document.getElementById(
                    `IsSubmitCheckbox-${part}-${row}`
                );
                if (submitCheckbox) {
                    submitCheckbox.checked = false;
                    updateValueForSubmit(submitCheckbox, part, row);
                }
            }
        });
    }
}

function updateValueForCritical(checkbox, partIndex, parameterRowIndex) {
    const hiddenInput = document.getElementById(
        `CriticalHidden-${partIndex}-${parameterRowIndex}`
    );
    if (hiddenInput) {
        hiddenInput.value = checkbox.checked ? "on" : "off";
    }
}

function updateValueForSubmit(checkbox, partIndex, parameterRowIndex) {
    const hiddenInput = document.getElementById(
        `IsSubmitHidden-${partIndex}-${parameterRowIndex}`
    );
    if (hiddenInput) {
        hiddenInput.value = checkbox.checked ? "on" : "off";
    }
}

function updateValueForQrcode(checkbox, partIndex, parameterRowIndex) {
    const hiddenInput = document.getElementById(
        `IsQrcodeHidden-${partIndex}-${parameterRowIndex}`
    );
    if (hiddenInput) {
        hiddenInput.value = checkbox.checked ? "on" : "off";
    }
}
function toggleCriticalSelect(partIndex, parameterRowIndex) {
    const checkbox = document.getElementById(
        `CriticalCheckbox-${partIndex}-${parameterRowIndex}`
    );
    const selectContainer = document.getElementById(
        `CriticalSelectContainer-${partIndex}-${parameterRowIndex}`
    );
    const select = document.getElementById(
        `CriticalSelect-${partIndex}-${parameterRowIndex}`
    );
    if (!checkbox || !selectContainer || !select) return;

    if (checkbox.checked) {
        selectContainer.style.display = "block";
    } else {
        selectContainer.style.display = "none";
        select.value = "";
    }
}

function generateFrequencySeries(partIndex, parameterRowIndex) {
    const qty = parseInt(document.getElementById("production_order_qty").value);
    Swal.fire({
        title: "Enter frequency (e.g., 1/15)",
        input: "text",
        inputValue: "1/",
        showCancelButton: true,
        confirmButtonText: "Generate",
        cancelButtonText: "Cancel",
        inputAttributes: {
            maxlength: 5,
            placeholder: "e.g. 1/15",
        },
        preConfirm: (value) => {
            if (!value || !value.startsWith("1/")) {
                return 'Frequency must start with "1/"';
            }
            const frequencyParts = value.split("/");
            if (frequencyParts.length !== 2)
                return 'Invalid format. Use "1/number"';

            const interval = parseInt(frequencyParts[1]);
            if (isNaN(interval) || interval <= 0)
                return "Enter a valid number.";

            let series = [1];
            for (let i = interval; i < qty; i += interval) {
                series.push(i);
            }
            series.push(qty);

            document.getElementById(
                `frequencyCriteria-${partIndex}-${parameterRowIndex}`
            ).value = value;
            document.getElementById(
                `selectedFrequencies-${partIndex}-${parameterRowIndex}`
            ).value = value;
        },
    });
}

function calculateMean(partIndex) {
    const extraContainer = document.getElementById(
        `NewExtraInputs${partIndex}`
    );
    if (!extraContainer) return;

    const uclInputs = extraContainer.querySelectorAll(
        `input[name="NewExtraUcl${partIndex}[]"]`
    );
    const lclInputs = extraContainer.querySelectorAll(
        `input[name="NewExtraLcl${partIndex}[]"]`
    );
    const meanInputs = extraContainer.querySelectorAll(
        `input[name="NewExtraMean${partIndex}[]"]`
    );

    uclInputs.forEach((uclInput, i) => {
        const lclInput = lclInputs[i];
        const meanInput = meanInputs[i];

        const uclValue = uclInput.value.trim();
        const lclValue = lclInput.value.trim();

        if (
            uclValue &&
            lclValue &&
            /^[+-]?(\d+(\.\d*)?|\.\d+)$/.test(uclValue) &&
            /^[+-]?(\d+(\.\d*)?|\.\d+)$/.test(lclValue)
        ) {
            const ucl = parseFloat(uclValue);
            const lcl = parseFloat(lclValue);

            if (ucl < lcl) {
                Swal.fire({
                    icon: "error",
                    title: "Invalid Input",
                    text: "UCL should not be less than LCL.",
                }).then(() => {
                    uclInput.value = "";
                    if (meanInput) meanInput.value = "";
                });
            } else {
                if (meanInput) {
                    meanInput.value = ((ucl + lcl) / 2).toFixed(3);
                }
            }
        } else {
            if (meanInput) meanInput.value = "";
        }
    });
}

function validateNumberInput(input) {
    let value = input.value.replace(/[^0-9.-]/g, "");
    const parts = value.split(".");
    if (parts.length > 2) {
        value = parts[0] + "." + parts.slice(1).join("");
    }
    if (value.indexOf("-") > 0 || (value.match(/-/g) || []).length > 1) {
        value = value.replace("-", "");
    }
    input.value = value;
}
