document.addEventListener("DOMContentLoaded", () => {
	// Animate the card container
	gsap.from(".card", {
		opacity: 0,
		y: 50,
		duration: 1,
		ease: "power2.out",
		delay: 0.2,
	});
});
