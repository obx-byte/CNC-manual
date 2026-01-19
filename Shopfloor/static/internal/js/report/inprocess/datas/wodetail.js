setTimeout(function () {
    const tableHolder = document.querySelector(
        "#report-table .tabulator-tableholder"
    );

    if (!tableHolder) return;

    tableHolder.addEventListener(
        "wheel",
        function (e) {
            if (e.deltaY !== 0) {
                e.preventDefault(); // ✅ stop vertical
                tableHolder.scrollLeft += e.deltaY; // ✅ move horizontal
            }
        },
        { passive: false }
    );
}, 300);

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
