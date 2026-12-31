(() => {

    const icons = {

        "Admin Dashboard": `
            <rect x="3" y="3" width="7" height="7" rx="1"/>
            <rect x="14" y="3" width="7" height="7" rx="1"/>
            <rect x="3" y="14" width="7" height="7" rx="1"/>
            <rect x="14" y="14" width="7" height="7" rx="1"/>
        `,

        "User Management": `
            <circle cx="9" cy="7" r="3"/>
            <path d="M3 21v-3a6 6 0 0 1 12 0v3"/>
            <path d="M16 4a3 3 0 0 1 0 6"/>
            <path d="M21 21v-3a6 6 0 0 0-4-5"/>
        `,

        "Find Parking": `
            <path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z"/>
            <circle cx="12" cy="10" r="3"/>
        `,

        "Parking Sessions": `
            <path d="m5 11 2-6h10l2 6"/>
            <rect x="3" y="11" width="18" height="7" rx="2"/>
            <path d="M5 18v3M19 18v3M6 14h2M16 14h2"/>
        `,

        
        "Advanced Analytics": `
            <path d="M3 3v18h18"/>
            <rect x="6" y="12" width="3" height="5" rx="1"/>
            <rect x="11" y="8" width="3" height="9" rx="1"/>
            <rect x="16" y="4" width="3" height="13" rx="1"/>
        `,

        "Analytics": `
            <path d="M3 3v18h18"/>
            <path d="M7 16v-4M12 16V7M17 16v-7"/>
        `,

        "Parking Management": `
            <rect x="3" y="3" width="18" height="18" rx="3"/>
            <path d="M9 17V7h4a3 3 0 0 1 0 6H9"/>
        `,

        "Floor Management": `
            <path d="m12 2 10 5-10 5L2 7z"/>
            <path d="m2 12 10 5 10-5"/>
            <path d="m2 17 10 5 10-5"/>
        `,

        "Gate Control": `
            <rect x="3" y="3" width="6" height="6"/>
            <rect x="15" y="3" width="6" height="6"/>
            <rect x="3" y="15" width="6" height="6"/>
            <path d="M15 15h3v3h3v3h-6z"/>
        `,

        "ML Demand Prediction": `
            <rect x="5" y="5" width="14" height="14" rx="3"/>
            <rect x="9" y="9" width="6" height="6" rx="1"/>
            <path d="M9 2v3M15 2v3M9 19v3M15 19v3
                     M2 9h3M2 15h3M19 9h3M19 15h3"/>
        `,

        "Audit Logs": `
            <path d="m12 2 9 4v6c0 5-9 10-9 10S3 17 3 12V6z"/>
            <path d="m8 12 3 3 5-6"/>
        `,

        "My Profile": `
            <circle cx="12" cy="12" r="10"/>
            <circle cx="12" cy="9" r="3"/>
            <path d="M5 19a7 7 0 0 1 14 0"/>
        `,

        "Tamil Nadu Parking": `
            <path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3z"/>
            <path d="M9 3v15M15 6v15"/>
        `

    };


    function installAdminIcons() {

        const links = document.querySelectorAll(
            "nav a, aside a, .sidebar a, [class*='sidebar'] a"
        );


        links.forEach(link => {

            const text = link.textContent
                .replace(/\s+/g, " ")
                .trim()
                .toLowerCase();


            const label = Object.keys(icons)
                .sort((a, b) => b.length - a.length)
                .find(name =>
                    text.endsWith(name.toLowerCase())
                );


            if (!label) return;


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

                    ${icons[label]}

                </svg>

            `;


            const title = document.createElement("span");

            title.className = "sp-nav-label";

            title.textContent = label;


            link.classList.add(
                "sp-icon-link"
            );


            link.replaceChildren(
                icon,
                title
            );

        });

    }


    if (document.readyState === "loading") {

        document.addEventListener(

            "DOMContentLoaded",

            installAdminIcons

        );

    } else {

        installAdminIcons();

    }

})();