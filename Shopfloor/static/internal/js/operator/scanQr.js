var scanTimeout;
var scannedCode = "";
const employeeData = {
	code: "",
};
var step = 0;

function handleQRInput(event) {
	clearTimeout(scanTimeout);
	scannedCode += event.target.value;
	event.target.value = "";

	scanTimeout = setTimeout(() => {
		if (scannedCode) {
			const qrResult = document.getElementById("qr-reader-results");

			if (step === 0) {
				employeeData["code"] = scannedCode;

				$.ajax({
					url: scanQrConfig.verifyUrl,
					type: "POST",
					data: {
						employee_code: scannedCode,
					},
					headers: { "X-CSRFToken": scanQrConfig.csrfToken },
					success: function (response) {
						
						if (response.valid) {
							qrResult.innerHTML = `
                                <span>Employee Code Verified! Now Scan the Work Order QR Code.</span>
                                <img src="${scanQrConfig.workQrImg}" alt="Success" />
                            `;
							qrResult.classList.remove("loading");
							qrResult.classList.add("success");
							step = 1;
						} else {
							qrResult.innerHTML = `<span style="color:red;">Invalid Employee Code!</span>`;
							setTimeout(() => location.reload(), 2000);
							scannedCode = "";
						}
					},
					error: function () {
						qrResult.innerHTML = `<span style="color:red;">Error verifying employee.</span>`;
						setTimeout(() => location.reload(), 2000);
					},
				});
			} else if (step === 1) {
				var $form = $("<form>")
					.attr({
						method: "POST",
						action: scanQrConfig.processQrUrl,
					})
					.css("display", "none");

				$form.append(
					$("<input>").attr({
						type: "text",
						name: "work_order_id",
						value: scannedCode,
					})
				);
				$form.append(
					$("<input>").attr({
						type: "text",
						name: "employee_code",
						value: employeeData["code"],
					})
				);
				$form.append(
					$("<input>").attr({
						type: "text",
						name: "user_ip",
						value: scanQrConfig.userIp,
					})
				);
				$form.append(
					$("<input>").attr({
						type: "hidden",
						name: "csrfmiddlewaretoken",
						value: scanQrConfig.csrfToken,
					})
				);

				$("body").append($form);
				$form.submit();
			}
		}
		scannedCode = "";
	}, 500);
}

window.onload = () => {
	const qrInput = document.getElementById("qr-input");
	qrInput.addEventListener("input", handleQRInput);
	setTimeout(() => qrInput.focus(), 500);
	setInterval(() => qrInput.focus(), 1000);
};
