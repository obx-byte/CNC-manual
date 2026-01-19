$(".Initialcount").each(function () {
	var $this = $(this),
		countTo = $this.attr("data-count");

	$({ countNum: $this.text() }).animate(
		{
			countNum: countTo,
		},

		{
			duration: 1300,
			easing: "linear",
			step: function () {
				$this.text(Math.floor(this.countNum));
			},
			complete: function () {
				$this.text(this.countNum);
			},
		}
	);
});

flatpickr("#start_date", {
	dateFormat: "Y-m-d",
});

flatpickr("#end_date", {
	dateFormat: "Y-m-d",
});

var partSelect = new SlimSelect({
	select: "#partno",
});
