const csrftoken = document.getElementById("csrfTokenForQrcode").value;

document.addEventListener("DOMContentLoaded", function () {
	const refreshIcon = document.querySelector(".refreshIcon");
	if (refreshIcon) {
		refreshIcon.addEventListener("click", function () {
			location.reload(); // or window.location.reload();
		});
	}
});

function refreshPage() {
	location.reload();
}

$(document).ready(function () {
	$("#OperatorList").DataTable({
		order: [[0, "desc"]],
	});
});

$(document).ready(function () {
	$("#qrCodeForm").on("submit", function (e) {
		e.preventDefault();
		const qrData = $("#qr_data").val().trim();
		if (!qrData) {
			alert("Please enter valid data for the QR code.");
			return;
		}

		$.ajax({
			type: "POST",
			url: "/MakeQrCode/",
			data: {
				qr_data: qrData,
			},
			headers: {
				"X-CSRFToken": csrftoken,
			},
			success: function (response) {
				$("#qrCodeImage").attr("src", response.img_url).show();
				$("#employeeName").text(`Employee Name: ${response.employee_name}`);
				$("#resultContainer").show();
			},
			error: function (xhr) {
				const errorMessage =
					xhr.responseJSON?.error ||
					"An error occurred while generating the QR code.";
				Swal.fire({
					title: "Error!",
					text: errorMessage,
					icon: "error",
					confirmButtonText: "OK",
				});
			},
		});
	});
});
