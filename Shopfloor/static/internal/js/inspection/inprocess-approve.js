document.getElementById("select-all").addEventListener("click", function () {
	const checkboxes = document.querySelectorAll("input[type='checkbox']");
	checkboxes.forEach(function (checkbox) {
		checkbox.checked = true;
	});
});

document.getElementById("unselect-all").addEventListener("click", function () {
	const checkboxes = document.querySelectorAll("input[type='checkbox']");
	checkboxes.forEach(function (checkbox) {
		checkbox.checked = false;
	});
});
