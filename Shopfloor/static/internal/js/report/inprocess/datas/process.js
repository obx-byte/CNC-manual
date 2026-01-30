let table = new Tabulator("#report-table", {
    layout: "fitData",
    maxHeight: "600px",
    responsiveLayout: false,
    resizableColumns: true,
    movableColumns: true,
    pagination: "local",
    paginationSize: 20,
    paginationSizeSelector: [10, 20, 50, 100],
    paginationButtonCount: 7,

    placeholder: "❌ No records found",

    rowFormatter: function (row) {
        let data = row.getData();
        let el = row.getElement();

        el.style.backgroundColor = "";

        if (data.frequency_color_class === "bg-light-blue") {
            el.style.backgroundColor = "#d4e7ef";
        } else if (data.frequency_color_class === "bg-light-green") {
            el.style.backgroundColor = "#a6d5a6";
        } else if (data.frequency_color_class === "bg-light-yellow") {
            el.style.backgroundColor = "#fffbe6";
        }
    },

    columns: [
        { title: "WorkOrder No", field: "work_order_number", frozen: true },
        { title: "Date", field: "date", frozen: true },
        { title: "Time", field: "time", frozen: true },
        { title: "Shift", field: "shift" },
        { title: "Frequency", field: "frequency" },
        { title: "Machine No", field: "machineNumber" },
        { title: "Operator ID", field: "employee_code" },
        { title: "Tear Drop No", field: "tear_drop_no" },
        { title: "Parameter Name", field: "parameter_name" },
        { title: "Parameter Type", field: "method_of_inspection" },
        { title: "Type", field: "parameter_type" },
        { title: "USL", field: "ucl" },
        { title: "LSL", field: "lcl" },
        { title: "Value", field: "actualVal" },
        {
            title: "Status",
            field: "status",
            formatter: function (cell) {
                let v = cell.getValue();
                if (v === "OK") {
                    return "<span class='status-ok'>OK</span>";
                } else if (v === "NOT OK") {
                    return "<span class='status-not-ok'>NOT OK</span>";
                }
                return "-";
            },
        },
        {
            title: "Visual Result",
            field: "actualStatus",
            formatter: function (cell) {
                let v = cell.getValue();
                if (v === "OK") {
                    return "<span class='status-ok'>OK</span>";
                } else if (v === "NOT OK") {
                    return "<span class='status-not-ok'>NOT OK</span>";
                }
                return "-";
            },
        },
        { title: "Inspector ID", field: "inspection_id" },
        { title: "Inspection Date", field: "inspection_date" },
        { title: "Inspection Time", field: "inspection_time" },
        { title: "Inspection Type", field: "InspectionType" },
        { title: "Abnormal Situation", field: "abnormal_situation" },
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

document.addEventListener("DOMContentLoaded", function () {
    const tableHolder = document.querySelector(
        "#report-table .tabulator-tableholder"
    );

    if (tableHolder) {
        tableHolder.addEventListener(
            "wheel",
            function (e) {
                // If user scrolls with mouse wheel
                if (e.deltaY !== 0) {
                    e.preventDefault();
                    tableHolder.scrollLeft += e.deltaY; // ✅ convert vertical wheel → horizontal scroll
                }
            },
            { passive: false }
        );
    }

    const COL_WIDTH_KEY = "processflow_col_widths";

    // ✅ Restore saved widths on load
    let savedWidths = localStorage.getItem(COL_WIDTH_KEY);
    if (savedWidths) {
        savedWidths = JSON.parse(savedWidths);

        table.getColumns().forEach((col) => {
            let field = col.getField();
            if (savedWidths[field]) {
                col.setWidth(savedWidths[field]);
            }
        });
    }

    // ✅ Save width on every resize
    table.on("columnResized", function (column) {
        let widths = JSON.parse(localStorage.getItem(COL_WIDTH_KEY)) || {};
        widths[column.getField()] = column.getWidth();
        localStorage.setItem(COL_WIDTH_KEY, JSON.stringify(widths));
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

async function toBase64(url) {
    const res = await fetch(url);
    const blob = await res.blob();
    return new Promise((resolve) => {
        const reader = new FileReader();
        reader.onloadend = () => resolve(reader.result);
        reader.readAsDataURL(blob);
    });
}

$("#export-xlsx").click(function () {


    const visibleColumns = table
        .getColumns()
        .filter((col) => col.isVisible())
        .map((col) => col.getField());

    const filteredData = table.getData("active");

    if (!filteredData.length) {
        alert("No data available to export.");
        return;
    }

    table.download("xlsx", "Part_Wise_Report.xlsx", {
        sheetName: "Report",
        columns: visibleColumns,
    });
});

$("#export-csv").click(function () {
    table.download("csv", "Process_Report.csv");
});

$("#export-pdf").click(async function () {
    // ✅ Convert logos to Base64
    const lgbLogo = await toBase64(
        "{% static 'External_files/images/LGB_Logo.png' %}"
    );
    const rolonLogo = await toBase64(
        "{% static 'External_files/images/Rolon Logo.png' %}"
    );

    const { jsPDF } = window.jspdf;
    const doc = new jsPDF("l", "mm", "a4");

    // =========================
    // ✅ HEADER WITH LOGOS
    // =========================
    doc.addImage(lgbLogo, "PNG", 10, 8, 35, 15);
    doc.addImage(rolonLogo, "PNG", 250, 8, 35, 15);

    doc.setFont("helvetica", "bold");
    doc.setFontSize(16);
    doc.text("PART WISE REPORT", 148, 18, { align: "center" });

    // =========================
    // ✅ PART INFO + TOTAL PIECES
    // =========================
    doc.setFontSize(10);

    const totalPieces =
        document.getElementById("TotalPieces")?.innerText || "0";

    doc.autoTable({
        startY: 28,
        theme: "grid",
        body: [
            [
                "CONTROL PLAN NUMBER",
                "{{ part.control_plan_no }}",
                "CONTROL PLAN REV NO",
                "{{ part.control_plan_rev_no }}",
                "MATERIAL CODE",
                "{{ processflow.operation_name }}",
            ],

            [
                "PART NUMBER",
                "{{ part.part_number }}",
                "PART NAME",
                "{{ part.part_desc }}",
                "MATERIAL DESCRIPTION",
                "{{ processflow.description }}",
            ],

            ["TOTAL PIECES", totalPieces, "", "", "", ""],
        ],
        styles: { fontSize: 9 },
        columnStyles: {
            0: { cellWidth: 45 },
            1: { cellWidth: 45 },
            2: { cellWidth: 45 },
            3: { cellWidth: 45 },
            4: { cellWidth: 45 },
            5: { cellWidth: 45 },
        },
    });

    // =========================
    // ✅ TABULATOR DATA (ONLY VISIBLE COLUMNS, CORRECT ORDER)
    // =========================

    // ✅ Get ONLY visible columns in correct order
    const visibleColumns = table
        .getColumns()
        .filter((col) => col.isVisible())
        .map((col) => ({
            field: col.getField(),
            title: col.getDefinition().title,
        }));

    const pdfHead = [visibleColumns.map((col) => col.title)];

    const tableData = table.getData();
    const pdfBody = tableData.map((row) =>
        visibleColumns.map((col) => row[col.field] ?? "")
    );

    doc.autoTable({
        startY: doc.lastAutoTable.finalY + 5,
        head: pdfHead,
        body: pdfBody,
        styles: { fontSize: 7 },
        headStyles: { fillColor: [40, 40, 40] },
        margin: { left: 8, right: 8 },
        tableWidth: "auto",
    });

    // =========================
    // ✅ SAVE
    // =========================
    doc.save("Part_Wise_Report.pdf");
});
