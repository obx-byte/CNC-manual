document.querySelectorAll(".cookieCard").forEach((card, index) => {
	gsap.from(card, {
		scrollTrigger: {
			trigger: card,
			start: "top 90%",
			toggleActions: "play none none none",
		},
		opacity: 0,
		y: 50 * (index % 2 === 0 ? 1 : -1),
		duration: 0.8,
		delay: index * 0.05,
	});
});
