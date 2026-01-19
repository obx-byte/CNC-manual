document
	.getElementById("CreateIndexFlowForm")
	.addEventListener("keypress", function (event) {
		if (event.key === "Enter") {
			event.preventDefault();
		}
	});

function validateInputFor(inputId) {
	const input = document.getElementById(inputId);
	input.value = input.value.replace(/[^0-9]/g, "");
}

document.addEventListener("DOMContentLoaded", function () {
	const form = document.getElementById("CreateIndexFlowForm");

	form.addEventListener("submit", function (event) {
		event.preventDefault();
		this.submit();
	});
});

document
	.getElementById("CreateIndexFlowForm")
	.addEventListener("submit", function (event) {
		event.preventDefault();

		submitProcess();
	});
