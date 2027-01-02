const sidebarIcons = {

    "Overview":
        `<rect x="3" y="3" width="7" height="7" rx="1"/>
         <rect x="14" y="3" width="7" height="7" rx="1"/>
         <rect x="3" y="14" width="7" height="7" rx="1"/>
         <rect x="14" y="14" width="7" height="7" rx="1"/>`,

    "Find parking":
        `<path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z"/>
         <circle cx="12" cy="10" r="2.5"/>`,

    "My Parking Sessions":
        `<path d="M3 7h18"/>
         <path d="m17 3 4 4-4 4"/>
         <path d="M21 17H3"/>
         <path d="m7 13-4 4 4 4"/>`,

    "History & reports":
        `<path d="M3 3v18h18"/>
         <path d="m7 14 4-4 4 3 6-8"/>
         <path d="M17 5h4v4"/>`,

    "My profile":
        `<circle cx="12" cy="12" r="10"/>
         <circle cx="12" cy="9" r="3"/>
         <path d="M5 19a7 7 0 0 1 14 0"/>`,

    "Tamil Nadu Parking":
        `<path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3z"/>
         <path d="M9 3v15M15 6v15"/>`,

    "My Bookings":
        `<rect x="3" y="5" width="18" height="16" rx="2"/>
         <path d="M16 3v4M8 3v4M3 10h18"/>
         <path d="m8 15 3 3 5-5"/>`,

    "My Vehicles":
        `<path d="m5 11 2-6h10l2 6"/>
         <rect x="3" y="11" width="18" height="7" rx="2"/>
         <path d="M5 18v3M19 18v3M6 14h2M16 14h2"/>`,

    "Smart Recommendations":
        `<rect x="5" y="5" width="14" height="14" rx="3"/>
         <rect x="9" y="9" width="6" height="6" rx="1"/>
         <path d="M9 2v3M15 2v3M9 19v3M15 19v3
                  M2 9h3M2 15h3M19 9h3M19 15h3"/>`,

    "Admin Dashboard":
        `<rect x="3" y="3" width="18" height="18" rx="3"/>
         <path d="M7 16v-4M12 16V7M17 16v-6"/>`,

    "Parking Management":
        `<rect x="3" y="3" width="18" height="18" rx="3"/>
         <path d="M9 17V7h4a3 3 0 0 1 0 6H9"/>`,

    "Gate Control":
        `<rect x="3" y="4" width="18" height="16" rx="2"/>
         <path d="M8 4v16M16 4v16M3 10h18"/>`,

    "Demand Forecast":
        `<path d="M3 3v18h18"/>
         <path d="m6 16 5-5 4 2 6-9"/>`
};


function installSidebarIcons() {

    const links = document.querySelectorAll("a");

    links.forEach(link => {

        if (link.querySelector(".sp-nav-icon")) {
            return;
        }

        const text = link.textContent.trim();

        const label = Object.keys(sidebarIcons).find(name =>
            text.toLowerCase().endsWith(name.toLowerCase())
        );

        if (!label) {
            return;
        }

        // Restrict changes to navigation links.
        if (!link.closest("nav, aside, .sidebar, [class*='sidebar']")) {
            return;
        }

        // Remove the old symbol while retaining the link itself.
        link.replaceChildren();

        const icon = document.createElement("span");

        icon.className = "sp-nav-icon";

        icon.innerHTML = `
            <svg
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.7"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
            >
                ${sidebarIcons[label]}
            </svg>
        `;

        const title = document.createElement("span");

        title.className = "sp-nav-label";
        title.textContent = label;

        link.classList.add("sp-icon-link");

        link.append(icon, title);

    });

}


if (document.readyState === "loading") {

    document.addEventListener(
        "DOMContentLoaded",
        installSidebarIcons
    );

} else {

    installSidebarIcons();

}