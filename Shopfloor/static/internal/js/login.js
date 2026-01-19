document
	.getElementById("sign-in-form")
	.addEventListener("submit", function (event) {
		// Show loading animation
		document.getElementById("Loading_animation").style.display = "inline-block";
		// Hide login text
		document.getElementById("loginHide").style.display = "none";
		// Disable submit button
		document.getElementById("submitBtn").disabled = true;
	});

// Prevent back button navigation by forcing reload
document.addEventListener("DOMContentLoaded", function () {
	history.pushState(null, null, location.href);
	window.onpopstate = function () {
		history.go(0);
	};
});
