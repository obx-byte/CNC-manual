const tableData = JSON.parse(document.getElementById("table-data").textContent);

const invoiceInput = document.getElementById("invoice-number");
const approveBtn = document.getElementById("approve-btn");
const rejectBtn = document.getElementById("reject-btn");

// 🔹 get unique pieces from data
function getPieceCount() {
    const pieces = new Set();
    tableData.forEach((row) => {
        if (row.piece_color !== undefined) {
            pieces.add(row.piece_color);
        }
    });
    return pieces.size;
}

function updateButtonsState() {
    const pieceCount = getPieceCount();
    const invoiceFilled = invoiceInput.value.trim().length > 0;

    if (pieceCount === 5 && invoiceFilled) {
        approveBtn.disabled = false;
        rejectBtn.disabled = false;
    } else {
        approveBtn.disabled = true;
        rejectBtn.disabled = true;
    }
}

// 🔹 initial check (page load)
updateButtonsState();

// 🔹 re-check when invoice is typed
invoiceInput.addEventListener("input", updateButtonsState);

const table = new Tabulator("#report-table", {
    data: tableData,
    layout: "fitDataStretch",
    height: "300px", // scrollable like your old table
    pagination: "local",
    paginationSize: 20,
    movableColumns: true,
    resizableRows: true,

    rowFormatter: function (row) {
        const pieceColor = row.getData().piece_color;

        const colors = [
            "#cde3f3ff", // piece 1
            "#c3e5c6ff", // piece 2
            "#f3e2c6ff", // piece 3
            "#e9bccbff", // piece 4
            "#d2c4e9ff", // piece 5
        ];

        if (pieceColor !== undefined) {
            row.getElement().style.backgroundColor = colors[pieceColor];
        }
    },
    columns: [
        { title: "Work Order", field: "workorder_no" },
        {
            title: "Date",
            field: "date",
            formatter: (cell) => {
                const d = new Date(cell.getValue());
                return d.toLocaleDateString("en-GB", {
                    day: "2-digit",
                    month: "short",
                    year: "numeric",
                });
            },
        },
        { title: "Time", field: "time" },
        { title: "Shift", field: "shift" },
        { title: "Employee", field: "employee" },
        { title: "Tear Drop", field: "tear_drop" },
        { title: "Parameter", field: "parameter" },
        { title: "Method of Inspection", field: "method" },
        { title: "UCL", field: "ucl" },
        { title: "LCL", field: "lcl" },
        { title: "Value", field: "value" },

        {
            title: "Status",
            field: "status",
            formatter: (cell) => {
                const v = cell.getValue();
                const cls = v === "OK" ? "status-ok" : "status-fail";
                return `<span class="${cls}">${v}</span>`;
            },
        },
        {
            title: "Actual Status",
            field: "actualStatus",
            formatter: (cell) => {
                const v = cell.getValue();
                const cls = v === "OK" ? "status-ok" : "status-fail";
                return `<span class="${cls}">${v}</span>`;
            },
        },
    ],
});

$(document).ready(function () {
    $("#global-search").on("input", function () {
        let keyword = $(this).val().toLowerCase().trim();

        if (!keyword.length) {
            table.clearFilter();
            table.redraw(true); // ✅ recalc height
            return;
        }

        table.setFilter(function (data, filterParams) {
            for (let key in data) {
                if (data[key] !== null && data[key] !== undefined) {
                    if (
                        String(data[key]).toLowerCase().includes(filterParams)
                    ) {
                        return true;
                    }
                }
            }
            return false;
        }, keyword);

        table.redraw(true); // ✅ removes gray empty area immediately
    });
});

document.addEventListener("dblclick", function (e) {
    let handle = e.target.closest(".tabulator-col-resize-handle");
    if (!handle) return;

    let colEl = handle.parentElement;
    let field = colEl.getAttribute("tabulator-field");
    let column = table.getColumn(field);

    if (column) {
        column.fitToData(); // ✅ Auto fit width to cell content
    }
});
