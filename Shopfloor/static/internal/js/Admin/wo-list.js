$(document).ready(function () {
    $("#WorkOrderList").DataTable({
        processing: true,
        serverSide: true,
        ajax: {
            url: WORKORDER_API_URL,
            type: "GET",
        },
        columns: [
            { data: "part" },
            { data: "workOrderNumber" },
            { data: "perWorkOrderQuantity" },
            {
                data: "qr_code_url",
                render: function (data) {
                    return `<img src="${data}" class="Qrimage" />`;
                },
            },
            { data: "action", orderable: false, searchable: false },
        ],

        columnDefs: [{ targets: "_all", className: "text-center" }],
    });
});

$(document).on("click", ".view-qr-btn", function () {
    const qrSrc = $(this).data("qr");

    document.getElementById("modalQrImage").src = qrSrc;
    document.getElementById("downloadQrBtn").href = qrSrc;

    new bootstrap.Modal(document.getElementById("qrModal")).show();
});
