var scanTimeout;
var scannedCode = "";
const employeeData = { code: "" };
var step = 0;

// ---------- For Testing Only ----------
const TEST_EMPLOYEE_CODE = "1000124877"; // Hardcoded employee code
const TEST_WORK_ORDER_ID = "1218"; // Hardcoded work order QR
const AUTO_TEST = true; // set false to disable auto simulation
// --------------------------------------

function handleQRInput(event) {
    clearTimeout(scanTimeout);
    scannedCode += event.target.value;
    event.target.value = "";

    scanTimeout = setTimeout(processScannedCode, 500);
}

function processScannedCode() {
    if (!scannedCode) return;

    const qrResult = document.getElementById("qr-reader-results");

    if (step === 0) {
        employeeData["code"] = scannedCode;

        $.ajax({
            url: scanQrConfig.verifyUrl,
            type: "POST",
            data: { employee_code: scannedCode },
            headers: { "X-CSRFToken": scanQrConfig.csrfToken },
            success: function (response) {
                if (response.valid) {
                    qrResult.innerHTML = `
						<span>Employee Code Verified! Now Scan the Part Number QR Code.</span>
						<img src="${scanQrConfig.workQrImg}" alt="Success" />
					`;
                    qrResult.classList.remove("loading");
                    qrResult.classList.add("success");
                    step = 1;

                    // Simulate next scan automatically
                    if (AUTO_TEST) {
                        setTimeout(
                            () => simulateScan(TEST_WORK_ORDER_ID),
                            2000
                        );
                    }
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
            .attr({ method: "POST", action: scanQrConfig.processQrUrl })
            .css("display", "none");

        $form.append(
            $("<input>").attr({
                type: "text",
                name: "part_number_id",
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

    scannedCode = "";
}

function simulateScan(fakeValue) {
    clearTimeout(scanTimeout);
    scannedCode = fakeValue;
    processScannedCode();
}

window.onload = () => {
    const qrInput = document.getElementById("qr-input");
    qrInput.addEventListener("input", handleQRInput);

    setTimeout(() => qrInput.focus(), 500);
    setInterval(() => qrInput.focus(), 1000);

    // Simulate employee scan
    if (AUTO_TEST) {
        console.log("Simulating scan for testing... It Workorder Render Success Fully ");
        setTimeout(() => simulateScan(TEST_EMPLOYEE_CODE), 1500);
    }
};
