document.addEventListener("DOMContentLoaded", function () {
	const addPartBtn = document.getElementById("addPart-btn");
	const createUrl = addPartBtn.getAttribute("data-create-url");
	const csrfToken = document
		.querySelector("meta[name='csrf-token']")
		.getAttribute("content");

	addPartBtn.addEventListener("click", function () {
		Swal.fire({
			title: "Create Part Number",
			html: `
				<input type="text" id="part_no" class="form-control" placeholder="Part Number">
				<textarea id="part_desc" class="form-control mt-3" placeholder="Part Name"></textarea>
			`,
			confirmButtonText: "Save",
			showCancelButton: true,
			focusConfirm: false,
			preConfirm: () => {
				const part_no = document.getElementById("part_no").value.trim();
				const part_desc = document.getElementById("part_desc").value.trim();

				if (!part_no || !part_desc) {
					Swal.showValidationMessage(
						"Please enter both part number and description"
					);
					return false;
				}
				return { part_no, part_desc };
			},
		}).then((result) => {
			if (result.isConfirmed) {
				const { part_no, part_desc } = result.value;

				$.ajax({
					url: createUrl,
					type: "POST",
					headers: {
						"X-CSRFToken": csrfToken,
					},
					data: {
						part_no: part_no,
						part_desc: part_desc,
					},
					success: function (response) {
						if (response.success) {
							Swal.fire("Success!", response.message, "success").then(() => {
								location.reload();
							});
						} else {
							Swal.fire("Error", response.message, "error").then(() => {
								location.reload();
							});
						}
					},
					error: function (xhr, status, error) {
						Swal.fire(
							"Error",
							"An unexpected error occurred: " + error,
							"error"
						).then(() => {
							location.reload();
						});
					},
				});
			}
		});
	});
});
