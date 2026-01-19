const csrftoken = document.getElementById("csrfToken").value;

$("#invoiceForm").on("submit", function (e) {
    e.preventDefault();
    const invoiceNumber = $("#invoice_number").val();

    $("#loading-spinner, #loading-overlay").show();

    $.ajax({
        url: "get_invoice_sample/",
        type: "POST",
        data: {
            invoice_number: invoiceNumber,
            csrfmiddlewaretoken: csrftoken,
        },
        success: function (data) {
            $("#loading-spinner, #loading-overlay").hide();

            if (data.error) {
                Swal.fire({
                    icon: "error",
                    title: "Error",
                    text: data.error,
                });
                return;
            }

            $("#preview_invoice_number").text(invoiceNumber);

            $("#preview_vendor_name").text(data.invoiceSet.vendor_name);
            $("#preview_invoice_date").text(data.invoiceSet.invoice_date);
            $("#preview_material_description").text(
                data.invoiceSet.materialDescription
            );

            $("#batchesContainer").empty();

            // Batches
            data.batches.forEach((batch, index) => {
                $("#batchesContainer").append(`
                    <div class="col-12">
                        <ul>
                            <li>
                                <span class="batch-no" data-val="${batch.batch_no}"> <span class="respBatch respBatchNo" >Batch Number :</span> ${batch.batch_no}</span>
                                <span class="batch-qty text-muted" data-val="${batch.batch_qty}"><span class="respBatch respBatchNo" >Qty :</span> ${batch.batch_qty}</span>
                            </li>
                        </ul>
                    </div>
                `);
            });

            $("#sampleData").fadeIn();
        },
        error: function (xhr, status, error) {
            $("#loading-spinner, #loading-overlay").hide();

            let errMsg = "Something went wrong!";
            if (xhr.responseJSON && xhr.responseJSON.error) {
                errMsg = xhr.responseJSON.error;
            }

            Swal.fire({
                icon: "error",
                title: "Server Error",
                text: errMsg,
            });
        },
    });
});
$("#confirmForm").on("submit", function (e) {
    e.preventDefault();

    const invoiceNumber = $("#preview_invoice_number").text();
    const invoiceQty = $("#preview_invoice_qty").text();
    const invoiceDate = $("#preview_invoice_date").text();
    const materialDescription = $("#preview_material_description").text();
    const vendorName = $("#preview_vendor_name").text();

    const batchNos = $(".batch-no")
        .map(function () {
            return $(this).data("val");
        })
        .get();
    const batchQtys = $(".batch-qty")
        .map(function () {
            return $(this).data("val");
        })
        .get();

    $.ajax({
        url: "/save_invoice/",
        type: "POST",
        dataType: "json", // 👈 Force jQuery to treat it as JSON
        data: {
            invoice_number: invoiceNumber,
            invoice_qty: invoiceQty,
            "batch_no[]": batchNos,
            "batch_qty[]": batchQtys,
            redirect_to: "/batchList", // ✅ ADD THIS
            invoiceDate: invoiceDate,
            materialDescription: materialDescription,
            vendorName: vendorName,
            csrfmiddlewaretoken: csrftoken,
        },
        success: function (response) {
            Swal.fire({
                title: "Success!",
                text: response.message || "No message returned",
                icon: "success",
                confirmButtonText: "OK",
            }).then((result) => {
                if (result.isConfirmed) {
                    window.location.href = response.redirect_url;
                }
            });
        },
        error: function (xhr, status, error) {
            let message = "Something went wrong. Please try again.";

            if (xhr.responseJSON && xhr.responseJSON.message) {
                message = xhr.responseJSON.message;
            }

            Swal.fire({
                title: "Error!",
                text: message,
                icon: "error",
                confirmButtonText: "OK",
            });
        },
    });
});
