document.addEventListener("DOMContentLoaded", () => {

    const cards = document.querySelectorAll(
        ".booking-countdown[data-expires-at]"
    );

    cards.forEach(card => {

        const expiresAt =
            Number(card.dataset.expiresAt) * 1000;

        const serverTime =
            Number(card.dataset.serverTime) * 1000;

        const clockOffset =
            serverTime - Date.now();

        const total = 15 * 60;

        const timer = card.querySelector(
            ".booking-countdown-time"
        );

        const progress = card.querySelector(
            ".booking-countdown-progress"
        );

        const note = card.querySelector(
            ".booking-countdown-note"
        );

        if (
            !Number.isFinite(expiresAt) ||
            !Number.isFinite(serverTime) ||
            !timer ||
            !progress
        ) {
            return;
        }

        let interval;

        function updateCountdown() {

            const now = Date.now() + clockOffset;

            const remaining = Math.max(
                0,
                Math.ceil((expiresAt - now) / 1000)
            );

            const minutes = Math.floor(remaining / 60);
            const seconds = remaining % 60;

            timer.textContent =
                String(minutes).padStart(2, "0") +
                " : " +
                String(seconds).padStart(2, "0");

            progress.style.width =
                Math.min(
                    100,
                    remaining / total * 100
                ) + "%";

            card.classList.toggle(
                "urgent",
                remaining <= 180
            );

            if (remaining === 0) {

                clearInterval(interval);

                timer.textContent = "00 : 00";

                if (note) {
                    note.textContent =
                        "Check-in window ended. Refreshing booking status...";
                }

                setTimeout(() => {
                    window.location.reload();
                }, 1500);
            }

        }

        interval = setInterval(
            updateCountdown,
            1000
        );

        updateCountdown();

    });

});