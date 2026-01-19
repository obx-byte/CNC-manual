document.addEventListener("DOMContentLoaded", function () {
	$("#createProjectBtn").click(function () {
		const plantOptionsHtml = $("#plant-options-template").html(); // Get options from hidden select

		Swal.fire({
			title: "Add New Project",
			html: `
				<input type="text" id="project_title" class="form-control" placeholder="Project Title" required>
				<select id="plant_id" class="form-control mt-3" required>
					${plantOptionsHtml}
				</select>
			`,
			focusConfirm: false,
			showCancelButton: true,
			confirmButtonText: "Next",
			cancelButtonText: "Cancel",
			preConfirm: () => {
				const projectTitle = $("#project_title").val();
				const plantId = $("#plant_id").val();
				if (!projectTitle || !plantId) {
					Swal.showValidationMessage(
						"Please enter a project title and select a plant"
					);
					return false;
				}
				return { projectTitle, plantId };
			},
		}).then((result) => {
			if (result.isConfirmed) {
				const { projectTitle, plantId } = result.value;

				Swal.fire({
					title: "Are you sure you want to create this project?",
					text: `Project Title: ${projectTitle} \nPlant: ${plantId}`,
					icon: "warning",
					showCancelButton: true,
					confirmButtonText: "Yes, create it!",
					cancelButtonText: "No, cancel",
				}).then((confirmResult) => {
					if (confirmResult.isConfirmed) {
						const csrfToken = document
							.querySelector("meta[name='csrf-token']")
							.getAttribute("content");

						$.ajax({
							url: "/projectCreation", // or use data-url from HTML if dynamic
							method: "POST",
							data: {
								project_title: projectTitle,
								plant_id: plantId,
							},
							headers: {
								"X-CSRFToken": csrfToken,
							},
							success: function (response) {
								if (response.success) {
									Swal.fire({
										title: "Success!",
										text: "Project created successfully!",
										icon: "success",
										confirmButtonText: "OK",
									}).then(() => {
										location.reload();
									});
								} else {
									Swal.fire("Error", "Failed to create project.", "error");
								}
							},
							error: function () {
								Swal.fire(
									"Error",
									"An error occurred. Please try again.",
									"error"
								);
							},
						});
					} else {
						Swal.fire("Cancelled", "Project creation was cancelled.", "info");
					}
				});
			}
		});
	});
});
