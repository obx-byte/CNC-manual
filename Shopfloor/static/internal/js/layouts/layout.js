paceOptions = {
    ajax: true,
    document: true,
    eventLag: false,
    restartOnRequestAfter: false,
};

AOS.init({
    once: false,
});

// window.addEventListener("pageshow", function (event) {
// 	if (event.persisted) {
// 		location.reload(true);
// 	}
// });

// window.onpopstate = function (event) {
//     location.reload();
// };

document.addEventListener("DOMContentLoaded", () => {
    const fullscreenUrls = [
        "/qrworkorder/",
        "/scan_process_qr_page",
        "/fiscanqr",
        "/fiUpdate",
    ];

    const currentPath = window.location.pathname;

    if (fullscreenUrls.includes(currentPath)) {
        const enableFullscreen = () => {
            const doc = document.documentElement;
            if (doc.requestFullscreen) {
                doc.requestFullscreen();
            } else if (doc.mozRequestFullScreen) {
                // Firefox
                doc.mozRequestFullScreen();
            } else if (doc.webkitRequestFullscreen) {
                // Chrome, Safari, Edge
                doc.webkitRequestFullscreen();
            } else if (doc.msRequestFullscreen) {
                // IE/Edge
                doc.msRequestFullscreen();
            }
            // Remove the event listener after fullscreen is triggered
            document.removeEventListener("click", enableFullscreen);
        };

        // Listen for the first user gesture (click or touch) to enter fullscreen
        document.addEventListener("click", enableFullscreen);
        document.addEventListener("touchstart", enableFullscreen);
    }
});
