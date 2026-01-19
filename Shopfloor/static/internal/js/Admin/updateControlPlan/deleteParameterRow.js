document.addEventListener("DOMContentLoaded", function () {
	document
		.querySelectorAll(".RemoveParameterButton")
		.forEach(function (button) {
			button.addEventListener("click", function () {
				const parameterId = this.getAttribute("data-id");
				deleteParameterRowNew(parameterId);
			});
		});
});

function deleteParameterRowNew(parameterId) {
	Swal.fire({
		title: "Are you sure?",
		text: "This action cannot be undone!",
		icon: "warning",
		showCancelButton: true,
		confirmButtonColor: "#d33",
		cancelButtonColor: "#3085d6",
		confirmButtonText: "Yes, delete it!",
		cancelButtonText: "Cancel",
	}).then((result) => {
		if (result.isConfirmed) {
			const parameterRow = document.getElementById("parameter-" + parameterId);
			if (parameterRow) {
				parameterRow.remove();
				Swal.fire("Deleted!", "The parameter has been removed.", "success");
			}
		}
	});
}
