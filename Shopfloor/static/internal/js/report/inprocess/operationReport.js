flatpickr("#dateFilter1", {
	dateFormat: "Y-m-d",
});

flatpickr("#dateFilter2", {
	dateFormat: "Y-m-d",
});

var shiftSelect = new SlimSelect({
	select: "#shift",
});

var partSelect = new SlimSelect({
	select: "#part_no",
});

document.getElementById("clearBtn").addEventListener("click", function () {
	document.querySelector("form").reset();

	document.getElementById("dateFilter1").value = "";
	document.getElementById("dateFilter2").value = "";

	document.getElementById("shift").value = "";
	shiftSelect = new SlimSelect({
		select: "#shift",
	});

	shiftSelect.setSelected([]);
	document.getElementById("part_no").value = "";

	partSelect = new SlimSelect({
		select: "#part_no",
	});

	partSelect.setSelected([]);

	window.location.replace(window.location);
});

document.addEventListener("DOMContentLoaded", () => {
	const table = document.getElementById("ParametersTable");
	const tbody = table.querySelector("tbody");

	const rows = Array.from(tbody.querySelectorAll("tr"));

	rows.sort((a, b) => {
		const dateA = new Date(`${a.cells[0].innerText} ${a.cells[1].innerText}`);
		const dateB = new Date(`${b.cells[0].innerText} ${b.cells[1].innerText}`);
		return dateA - dateB;
	});

	rows.forEach((row) => tbody.appendChild(row));
});
