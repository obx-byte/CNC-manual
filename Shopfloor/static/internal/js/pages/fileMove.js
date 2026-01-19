const csrftoken = document.getElementById("csrfTokenForMove").value;

let currentFolderPath = "/home/pi";

$("#view-files").on("click", function () {
	loadFiles(currentFolderPath);
});

function loadFiles(folderPath) {
	const formData = {
		ip: $('input[name="ip"]').val(),
		username: $('input[name="username"]').val(),
		password: $('input[name="password"]').val(),
		folder_path: folderPath,
	};

	$.ajax({
		url: "/view_remote_files/",
		type: "POST",
		headers: { "X-CSRFToken": csrftoken },
		contentType: "application/json",
		data: JSON.stringify(formData),
		success: function (data) {
			const fileList = data.files;
			$("#file-list").empty();
			document.querySelector(".containerPadding").classList.add("pb-2");

			if (fileList.length === 0) {
				$("#file-list").append(
					'<div class="col-12 "><p>No files found in remote folder.</p></div>'
				);
			} else {
				fileList.forEach((file) => {
					let iconClass = "";
					let colorClass = "";

					if (file.is_folder) {
						iconClass = "bi-folder-fill";
						colorClass = "text-warning";
					} else {
						const ext = file.name.split(".").pop().toLowerCase();
						switch (ext) {
							case "py":
								iconClass = "bi-filetype-py";
								colorClass = "text-info";
								break;
							case "log":
								iconClass = "bi-file-earmark-text";
								colorClass = "text-muted";
								break;
							case "json":
								iconClass = "bi-braces";
								colorClass = "text-success";
								break;
							case "db":
							case "sqlite3":
								iconClass = "bi-database";
								colorClass = "text-secondary";
								break;
							default:
								iconClass = "bi-file-earmark";
								colorClass = "text-primary";
						}
					}

					$("#file-list").append(`
                    <div class="col-xl-2 col-lg-3 col-md-4 col-sm-6 mb-2 mt-3">
                        <div class="card text-center shadow-sm h-100" id="FilePoint" >
                            <div class="card-body d-flex flex-column align-items-center justify-content-center">
                                <i class="iconSize bi ${iconClass} ${colorClass}" ></i>
                                <div class="small mt-2 text-break">${file.name}</div>
                            </div>
                        </div>
                    </div>
                `);

					if (file.is_folder) {
						$(`#file-list .card-body`)
							.last()
							.on("click", function () {
								currentFolderPath = `${folderPath}/${file.name}`;
								loadFiles(currentFolderPath);
								$("#back-button").show();
							});
					}
				});
			}
		},
		error: function (xhr) {
			Swal.fire({
				icon: "error",
				title: "Error loading files",
				text: xhr.responseText || "An unknown error occurred.",
				confirmButtonColor: "#d33",
			});
		},
	});
}

$("#back-button").on("click", function () {
	const parentFolderPath = currentFolderPath.substring(
		0,
		currentFolderPath.lastIndexOf("/")
	);
	if (parentFolderPath) {
		currentFolderPath = parentFolderPath;
		loadFiles(currentFolderPath);
	} else {
		$("#back-button").hide();
	}
});

$("#transfer-form").on("submit", function (e) {
	e.preventDefault();

	const formData = {
		ip: $('input[name="ip"]').val(),
		username: $('input[name="username"]').val(),
		password: $('input[name="password"]').val(),
	};

	$.ajax({
		url: "/transfer_folder/",
		type: "POST",
		headers: { "X-CSRFToken": csrftoken },
		contentType: "application/json",
		data: JSON.stringify(formData),
		success: function (data) {
			Swal.fire({
				icon: "success",
				title: data.status || "Success",
				text: data.message || "Folder transferred successfully!",
			});
		},
		error: function (xhr) {
			Swal.fire({
				icon: "error",
				title: "Error",
				text: xhr.responseText || "Something went wrong during transfer.",
			});
		},
	});
});
