$(document).ready(function () {
	$("#FoaMB").DataTable();
});

let logoUrl = window.APP_CONFIG?.STATIC_LOGO_URL || "";
let csrfToken = window.APP_CONFIG?.CSRF_TOKEN || "";

$(document).ready(function () {
	var processflowNumber = $("#operation_idd").val();
	var ReportNumber = $("#report_idd").val();

	$(".open-modal").on("click", function () {
		let processflowId = $(this).data("processflow");
		let reportNumber = $(this).data("report");

		let extraData = {
			processflow_id: null,
			report_number: null,
		};

		$("#myModal").modal("show");

		$.ajax({
			url: `/foa_pc_report/${processflowId}/${reportNumber}/`,
			method: "GET",
			dataType: "json",
			success: function (response) {
				let modalContent = `
                        <div class="container-fluid">
                            <div class="row p-3 justify-content-center">
                                <div class="col-lg-12 card">
                                    <div class="row justify-content-center mt-0 respRow" >
                                        <div class="col-md-3 mt-2 mb-1">
                                           <img class="RespLogo" src="${logoUrl}" alt="Left Logo">
                                        </div>
                                        <div class="col-md-6 mt-2 text-center mb-1">
                                            <div class="RespfoaHeading" >
                                                FIRST OFF APPROVAL REPORT
                                            </div>
                                        </div>
                                    </div>
                                    <div class="row mt-4 justify-content-around">
                                        <div class="col-md-6">
                                            <div class="mt-2 respF16">
                                                <span class="respColor"  >Part Name:</span> ${response.processflow.part_name}
                                            </div>
                                            <div class="mt-2 respF16">
                                                <span class="respColor" >Part Number:</span> ${response.processflow.part_number}
                                            </div>
                                            <div class="mt-2 respF16">
                                                <span class="respColor" >Control Plan No:</span> ${response.processflow.control_plan_no}
                                            </div>
                                            <div class="mt-2 respF16">
                                                <span class="respColor" >Operation Name:</span> ${response.processflow.operation_name}
                                            </div>
                                        </div>
                                        <div class="col-md-4">
                                            <div class="mt-2 respF16">
                                                <div><span class="text-black" >Date:</span> ${response.metadata.date}</div>
                                                <div><span class="text-black" >Time:</span> ${response.metadata.time}</div>
                                                <div><span class="text-black" >Operator:</span> ${response.metadata.operator}</div>
                                                <div><span class="text-black" >Machine No:</span> ${response.metadata.machine_number}</div>
                                            </div>
                                        </div>
                                    </div>
    
                                    <table class="mt-4 mb-3 Resptable" >
                                        <thead>
                                            <tr>
                                                <th class="thAppHead">SI No.</th>
                                                <th class="thAppHead">Tear Drop No</th>
                                                <th class="thAppHead">Parameter</th>
                                                <th class="thAppHead">USL</th>
                                                <th class="thAppHead">LSL</th>
                                                <th class="thAppHead">Method of Inspection</th>
                                                <th class="thAppHead">Spl char</th>
                                                <th class="thAppHead">FOA1</th> 
                                                <th class="thAppHead">FOA5</th> 
                   
                                            </tr>
                                        </thead>
                                        <tbody>
                    `;

				response.report_data.forEach((item, index) => {
					modalContent += `
                        <tr>
                            <td class="tdAppData">${index + 1}.</td>
                            <td class="tdAppData">${
															item.parameter_data.tear_drop_no
														}</td>
                            <td class="tdAppData">${
															item.parameter_data.parameter_name
														}</td>
                            <td class="tdAppData">${
															item.parameter_data.ucl || "-"
														}</td>
                            <td class="tdAppData">${
															item.parameter_data.lcl || "-"
														}</td>
                            <td class="tdAppData">${
															item.parameter_data.method_of_inspection
														}</td>
                            <td class="tdAppData">${
															item.parameter_data.critical_parameter_type || "-"
														}</td>
                            <td class="tdAppData">${item.FOA1 || "-"}</td>
                            <td class="tdAppData">${item.FOA5 || "-"}</td>
                        </tr>
                    `;
				});

				modalContent += `
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>
    
                        <form id="approvalForm">
                            <div class="row justify-content-center">
                                <div class="col-md-5">
                                    <div class="form-group">
                                        <label for="approvalComment">Approver Id:</label>
                                        <input type="text" id="approvalId" name="approvalId" class="form-control" required>
                                    </div>
                                    <input type="hidden" id="operation_idd"  name="processflow_id">
                                    <input type="hidden" id="report_idd" name="report_number" >
                                    <div class="text-center mt-4">
                                        <button type="button" class="btn btn-success approveBtn">Approve</button>
                                        <button type="button" class="btn btn-danger ml-4 rejectBtn">Reject</button>
                                    </div>
                                </div>
                            </div>
                        </form>
                    `;

				$("#modalContent").html(modalContent);

				$("#processflowId").val(response.processflow_id);
				$("#reportNumber").val(response.report_number);

				$("#operation_idd").val(response.processflow_id);
				$("#report_idd").val(response.report_number);

				processflowNumber = response.processflow_id;
				ReportNumber = response.report_number;
			},
			error: function (error) {
				console.error("Error fetching data:", error);
				$("#modalContent").html("<p>Error loading data. Please try again.</p>");
			},
		});
	});

	$(document).on("click", ".approveBtn", function () {
		submitApproval("approved");
	});

	$(document).on("click", ".rejectBtn", function () {
		submitApproval("rejected");
	});

	function submitApproval(status) {
		const processflowData = processflowNumber;
		const reportData = ReportNumber;

		let approvalData = {
			approver_name: $("#approvalId").val(),
			processflow_id: processflowNumber,
			report_number: ReportNumber,
			status: status,
		};

		$.ajax({
			type: "POST",
			url: "/update_approvalPc/",
			data: JSON.stringify(approvalData),
			headers: {
				"X-CSRFToken": csrfToken,
			},
			contentType: "application/json",
			success: function (response) {
				Swal.fire({
					title: "Success!",
					text: "Foa product Change approved successfully!",
					icon: "success",
					confirmButtonText: "OK",
				}).then((result) => {
					if (result.isConfirmed) {
						location.reload(); // Reloads the page
					}
				});
				$("#myModal").modal("hide");
			},
			error: function (error) {
				console.error("Error updating approval:", error);
				alert("Failed to update approval status.");
			},
		});
	}
});
