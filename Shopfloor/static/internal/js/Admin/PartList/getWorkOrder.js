const csrftoken = document.getElementById("csrfTokenForPart").value;

$(document).ready(function () {
    $(document).on("click", ".GetWorkorders", function () {
        let materialCode = $(this).data("materialcode");
        let part_id = $(this).data("partid");
        let plantCode = $(this).data("plantcode");

        if (!materialCode) {
            alert("Material code is missing!");
            return;
        }

        $("#loading-spinner, #loading-overlay").show();

        $.ajax({
            type: "POST",
            url: getWorkOrderDataUrl, // <-- define in template using a global var
            data: {
                sapMaterialCode: materialCode,
                plantCode: plantCode,
            },
            headers: {
                "X-CSRFToken": csrftoken,
            },
            success: function (response) {
                try {
                    if (response.error) {
                        alert(response.error);
                        $("#loading-spinner, #loading-overlay").hide();
                        return;
                    }

                    let woData = response.wo_data;
                    let production_order_qty = response.total_qty;

                    if (woData.length === 0) {
                        Swal.fire({
                            icon: "warning",
                            title: "No Work Orders",
                            text: "No work orders found for this material!",
                        });
                        $("#loading-spinner, #loading-overlay").hide();
                        return;
                    }

                    $.ajax({
                        type: "POST",
                        url: workOrderSubmissionUrl, // define this globally
                        data: {
                            workOrderNumbers12: JSON.stringify(woData),
                            production_order_qty: production_order_qty,
                            part_id: part_id,
                        },
                        headers: {
                            "X-CSRFToken": csrftoken,
                        },
                        success: function (response) {
                            $("#loading-spinner, #loading-overlay").hide();

                            Swal.fire({
                                icon: "success",
                                title: "Success",
                                text: "Work order submitted successfully!",
                            });
                        },
                        error: function (xhr) {
                            console.error("Submission Error", xhr);
                            $("#loading-spinner, #loading-overlay").hide();
                            Swal.fire({
                                icon: "error",
                                title: "Error",
                                text:
                                    "Error submitting form: " +
                                    xhr.responseText,
                            });
                        },
                    });
                } catch (e) {
                    console.error("Success block error", e);
                    $("#loading-spinner, #loading-overlay").hide();
                }
            },
            error: function (xhr) {
                console.error("Initial Request Error", xhr);
                $("#loading-spinner, #loading-overlay").hide();

                let errorMessage = "An unexpected error occurred.";

                try {
                    const response = JSON.parse(xhr.responseText);
                    if (response.error) {
                        errorMessage = response.error;
                    }
                } catch (e) {
                    console.warn("Could not parse JSON:", e);
                }

                Swal.fire({
                    icon: "error",
                    title: "Error",
                    text: errorMessage,
                });
            },
        });
    });
});
