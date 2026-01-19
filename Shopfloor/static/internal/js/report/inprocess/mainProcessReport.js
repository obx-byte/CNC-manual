flatpickr("#dateFilter1", {
	dateFormat: "Y-m-d",
});

flatpickr("#dateFilter2", {
	dateFormat: "Y-m-d",
});

var shiftSelect = new SlimSelect({
	select: "#shift",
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

	window.location.replace(window.location);
});
