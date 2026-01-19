const csrftoken = document.getElementById("csrfToken").value;

$(document).ready(function () {
	$("#RmTable").DataTable();
});

$(document).ready(function () {
	let HeatID = "";

	$(document).on("click", "#SupplierMiltc", function () {
		HeatID = $(this).data("heat");
		$("#supplierHeatId").val(HeatID);
		$("#supplierMiltcModal").modal("show");
	});

	$(document).on("click", "#InwardDimension", function () {
		HeatID = $(this).data("heat");
		$("#inwardHeatId").val(HeatID);
		$("#inwardDimensionModal").modal("show");
	});

	$(document).on("click", "#ExternalLab", function () {
		HeatID = $(this).data("heat");
		$("#ExternalHeatId").val(HeatID);
		$("#ExternalLabModal").modal("show");
	});

	$(document).on("click", "#InternalLab", function () {
		HeatID = $(this).data("heat");
		$("#InternalHeatId").val(HeatID);
		$("#InternalLabModal").modal("show");
	});

	FilePond.registerPlugin(FilePondPluginFileValidateType);

	FilePond.create(document.querySelector("#filepondInput1"), {
		acceptedFileTypes: ["application/pdf"], // Restrict to PDF only
		maxFileSize: "3MB", // Limit to 3MB,
		labelFileTypeNotAllowed: "Only PDF files are allowed.",
		fileValidateTypeLabelExpectedTypes: "Expected a PDF",
		credits: false,
		server: {
			process: {
				url: "/rm_supplier/",
				method: "POST",
				headers: {
					"X-CSRFToken": csrftoken,
				},
				ondata: (formData) => {
					formData.append("heat_id", HeatID);
					return formData;
				},
				onload: (res) => {
					try {
						const jsonResponse = JSON.parse(res);

						if (jsonResponse.error) {
							Swal.fire({
								icon: "error",
								title: "Upload Failed",
								text: jsonResponse.error,
							});
						} else {
							Swal.fire({
								icon: "success",
								title: "Success",
								text: jsonResponse.message,
							}).then(() => {
								location.reload();
							});
						}
					} catch (e) {
						console.error("Invalid JSON response:", res);
						Swal.fire({
							icon: "error",
							title: "Upload Failed",
							text: "Unexpected server response.",
						});
					}
				},
				onerror: (err) => {
					console.error("Upload error", err);
					Swal.fire({
						icon: "error",
						title: "Upload Failed",
						text: "An error occurred while uploading.",
					});
				},
			},
		},
	});

	FilePond.create(document.querySelector("#filepondInput2"), {
		acceptedFileTypes: ["application/pdf"], // Restrict to PDF only
		maxFileSize: "3MB", // Limit to 3MB,
		labelFileTypeNotAllowed: "Only PDF files are allowed.",
		fileValidateTypeLabelExpectedTypes: "Expected a PDF",
		credits: false,
		server: {
			process: {
				url: "/rm_inward/",
				method: "POST",
				headers: {
					"X-CSRFToken": csrftoken,
				},
				ondata: (formData) => {
					formData.append("heat_id", HeatID);
					return formData;
				},
				onload: (res) => {
					try {
						const jsonResponse = JSON.parse(res);

						if (jsonResponse.error) {
							Swal.fire({
								icon: "error",
								title: "Upload Failed",
								text: jsonResponse.error,
							});
						} else {
							Swal.fire({
								icon: "success",
								title: "Success",
								text: jsonResponse.message,
							}).then(() => {
								location.reload();
							});
						}
					} catch (e) {
						console.error("Invalid JSON response:", res);
						Swal.fire({
							icon: "error",
							title: "Upload Failed",
							text: "Unexpected server response.",
						});
					}
				},
				onerror: (err) => {
					console.error("Upload error", err);
					Swal.fire({
						icon: "error",
						title: "Upload Failed",
						text: "An error occurred while uploading.",
					});
				},
			},
		},
	});

	FilePond.create(document.querySelector("#filepondInput3"), {
		acceptedFileTypes: ["application/pdf"], // Restrict to PDF only
		maxFileSize: "3MB", // Limit to 3MB,
		labelFileTypeNotAllowed: "Only PDF files are allowed.",
		fileValidateTypeLabelExpectedTypes: "Expected a PDF",
		credits: false,
		server: {
			process: {
				url: "/rm_external/",
				method: "POST",
				headers: {
					"X-CSRFToken": csrftoken,
				},
				ondata: (formData) => {
					formData.append("heat_id", HeatID);
					return formData;
				},
				onload: (res) => {
					try {
						const jsonResponse = JSON.parse(res);

						if (jsonResponse.error) {
							Swal.fire({
								icon: "error",
								title: "Upload Failed",
								text: jsonResponse.error,
							});
						} else {
							Swal.fire({
								icon: "success",
								title: "Success",
								text: jsonResponse.message,
							}).then(() => {
								location.reload();
							});
						}
					} catch (e) {
						console.error("Invalid JSON response:", res);
						Swal.fire({
							icon: "error",
							title: "Upload Failed",
							text: "Unexpected server response.",
						});
					}
				},
				onerror: (err) => {
					console.error("Upload error", err);
					Swal.fire({
						icon: "error",
						title: "Upload Failed",
						text: "An error occurred while uploading.",
					});
				},
			},
		},
	});

	FilePond.create(document.querySelector("#filepondInput4"), {
		acceptedFileTypes: ["application/pdf"], // Restrict to PDF only
		maxFileSize: "3MB", // Limit to 3MB,
		labelFileTypeNotAllowed: "Only PDF files are allowed.",
		fileValidateTypeLabelExpectedTypes: "Expected a PDF",
		credits: false,
		server: {
			process: {
				url: "/rm_internal/",
				method: "POST",
				headers: {
					"X-CSRFToken": csrftoken,
				},
				ondata: (formData) => {
					formData.append("heat_id", HeatID);
					return formData;
				},
				onload: (res) => {
					try {
						const jsonResponse = JSON.parse(res);

						if (jsonResponse.error) {
							Swal.fire({
								icon: "error",
								title: "Upload Failed",
								text: jsonResponse.error,
							});
						} else {
							Swal.fire({
								icon: "success",
								title: "Success",
								text: jsonResponse.message,
							}).then(() => {
								location.reload();
							});
						}
					} catch (e) {
						console.error("Invalid JSON response:", res);
						Swal.fire({
							icon: "error",
							title: "Upload Failed",
							text: "Unexpected server response.",
						});
					}
				},
				onerror: (err) => {
					console.error("Upload error", err);
					Swal.fire({
						icon: "error",
						title: "Upload Failed",
						text: "An error occurred while uploading.",
					});
				},
			},
		},
	});
});
