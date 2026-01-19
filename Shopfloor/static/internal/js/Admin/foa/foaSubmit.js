const csrftoken = document.getElementById("csrfTokenForFoa").value;

$(document).ready(function () {
	const part_id = window.part_id_from_template;

	$("#updateParametersForm").submit(function (event) {
		event.preventDefault();

		if (!part_id) {
			Swal.fire({
				title: "Error",
				text: "Part ID not found.",
				icon: "error",
				confirmButtonText: "OK",
			});
			return;
		}

		let formData = {
			part_id: part_id,
		};

		$("input[type='checkbox']").each(function () {
			let name = $(this).attr("name");
			formData[name] = $(this).is(":checked");
		});

		$.ajax({
			url: window.foa_submit_url,
			type: "POST",
			data: {
				data: JSON.stringify(formData),
			},
			headers: {
				"X-CSRFToken": csrftoken,
			},
			success: function (response) {
				if (response.status && response.redirect_url) {
					Swal.fire({
						icon: "success",
						title: "Success",
						text: "Parameters updated successfully!",
						confirmButtonText: "OK",
					}).then(() => {
						window.location.href = response.redirect_url;
					});
				} else {
					Swal.fire({
						icon: "error",
						title: "Error",
						text: "Invalid response from server.",
						confirmButtonText: "OK",
					});
				}
			},
			error: function (xhr, status, error) {
				Swal.fire({
					title: "Error",
					text: "Failed to submit the control plan.",
					icon: "error",
					confirmButtonText: "OK",
				});
			},
		});
	});
});

$(document).ready(function () {
	// Sort rows based on the "Operation Name" column on page load
	function sortTableByOperationName() {
		var rows = $("#parameterTableBody tr").get();

		// Sorting the rows based on the "Operation Name"
		rows.sort(function (a, b) {
			var operationNameA = $(a).data("operation-name").toLowerCase();
			var operationNameB = $(b).data("operation-name").toLowerCase();

			if (operationNameA < operationNameB) return -1;
			if (operationNameA > operationNameB) return 1;
			return 0;
		});

		// Reorder rows in the table body after sorting
		$.each(rows, function (index, row) {
			$("#parameterTableBody").append(row);
		});
	}

	// Call the sorting function to sort the table on load
	sortTableByOperationName();
});
