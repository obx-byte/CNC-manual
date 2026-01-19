$(document).ready(function () {
	$("#CommonFolderLogs").DataTable({
		order: [[0, "desc"]],
		autoWidth: false,
		columns: [
			{ width: "120px" }, // Date
			{ width: "150px" }, // Folder Name
			{ width: "250px" }, // File Name
			{ width: "100px" }, // Status
			{ width: "300px" }, // Message
			{ width: "80px" }, // Deleted
		],
	});
});
