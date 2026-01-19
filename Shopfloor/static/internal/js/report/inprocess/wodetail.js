document.addEventListener("DOMContentLoaded", function () {
	const generateBtn = document.getElementById("generatepdf");
	if (generateBtn) {
		generateBtn.addEventListener("click", generatePDF);
	}
});

document.addEventListener("DOMContentLoaded", function () {
	const generateBtn = document.getElementById("generateExcel");
	if (generateBtn) {
		generateBtn.addEventListener("click", downloadExcel);
	}
});

function downloadExcel() {
	const generateBtn = document.getElementById("generateExcel");
	const workOrderNumber = generateBtn.dataset.workorder;

	const table = document.getElementById("report-table");
	const wb = XLSX.utils.table_to_book(table, { sheet: "Sheet 1" });
	XLSX.writeFile(wb, `${workOrderNumber}.xlsx`);
}

function generatePDF() {
	const generateBtn = document.getElementById("generatepdf");
	const workOrderNumber = generateBtn.dataset.workorder;

	const reportTable = document.getElementById("report-table");
	const reportHeader = document.querySelector(".report-header").outerHTML;
	const tableHeader = reportTable.querySelector("thead").outerHTML;
	const tableBodyRows = Array.from(reportTable.querySelectorAll("tbody tr"));

	const tempDiv = document.createElement("div");
	tempDiv.style.width = "100%";
	document.body.appendChild(tempDiv);

	const pageHeight = 820;
	let currentPageHeight = 0;
	let pageRows = [];

	tableBodyRows.forEach((row, index) => {
		const rowHeight = row.offsetHeight || 25;
		currentPageHeight += rowHeight;

		if (currentPageHeight > pageHeight || index === tableBodyRows.length - 1) {
			const pageContent = `
				<div class="page">
					${reportHeader}
					<table class="table table-bordered">
						${tableHeader}
						<tbody>${pageRows.map((r) => r.outerHTML).join("")}</tbody>
					</table>
				</div>
			`;
			tempDiv.innerHTML += pageContent;

			currentPageHeight = rowHeight;
			pageRows = [row];
		} else {
			pageRows.push(row);
		}
	});

	const opt = {
		margin: 0.5,
		filename: `${workOrderNumber}.pdf`,
		image: { type: "jpeg", quality: 0.98 },
		html2canvas: { scale: 2 },
		jsPDF: { unit: "in", format: "letter", orientation: "landscape" },
	};

	html2pdf()
		.from(tempDiv)
		.set(opt)
		.save()
		.finally(() => {
			tempDiv.remove();
		});
}
