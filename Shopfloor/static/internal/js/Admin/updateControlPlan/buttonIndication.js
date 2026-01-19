document.addEventListener("DOMContentLoaded", function () {
	const controlPlanRevNoInput = document.getElementById("control-plan-rev-no");
	const sapMaterialCode = document.getElementById("sap_job_number");
	const productionOrderQty = document.getElementById("production_order_qty");
	const frequencyRemoval = document.querySelectorAll(".FrequencyRemoval");
	const Submitbutton = document.getElementById("SubmitButton");
	const AddParameterButton = document.querySelectorAll(".AddParameterButton");
	const RemoveParameterButton = document.querySelectorAll(
		".RemoveParameterButton"
	);
	const RemoveProcessButton = document.querySelectorAll(".RemoveProcessButton");

	controlPlanRevNoInput.addEventListener("input", function () {
		const isControlPlanRevNoNotEmpty =
			controlPlanRevNoInput.value.trim() !== "";

		if (isControlPlanRevNoNotEmpty) {
			sapMaterialCode.removeAttribute("readonly");
		} else {
			sapMaterialCode.setAttribute("readonly", true);
		}

		// Loop through all existing-parameter containers
		document.querySelectorAll(".existing-parameter").forEach((container) => {
			const inputs = container.querySelectorAll("input, select, textarea");
			inputs.forEach((input) => {
				if (input.type === "checkbox") {
					input.readOnly = !isControlPlanRevNoNotEmpty;
				} else {
					input.readOnly = !isControlPlanRevNoNotEmpty;
				}
			});
		});

		RemoveParameterButton.forEach((button) => {
			button.disabled = !isControlPlanRevNoNotEmpty;
		});

		RemoveProcessButton.forEach((button) => {
			button.disabled = !isControlPlanRevNoNotEmpty;
		});

		frequencyRemoval.forEach((button) => {
			button.disabled = !isControlPlanRevNoNotEmpty;
		});

		AddParameterButton.forEach((button) => {
			button.disabled = !isControlPlanRevNoNotEmpty;
		});

		Submitbutton.disabled = !isControlPlanRevNoNotEmpty;
	});
});

function validateInputFor(inputId) {
	const input = document.getElementById(inputId);
	input.value = input.value.replace(/[^0-9]/g, "");
}

document.addEventListener("DOMContentLoaded", function () {
	const form = document.querySelector("form");

	form.addEventListener("keydown", function (event) {
		if (event.key === "Enter") {
			event.preventDefault(); // Prevent the form from submitting
		}
	});
});
