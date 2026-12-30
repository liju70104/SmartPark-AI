(() => {

    const KEY = "smartpark-theme";

    let theme = "dark";

    try {

        const saved = localStorage.getItem(KEY);

        if (saved === "light" || saved === "dark") {

            theme = saved;

        }

    } catch (error) {

        // Dark theme remains the default.

    }


    const root = document.documentElement;

    root.dataset.spTheme = theme;


    const sunIcon = `

        <svg viewBox="0 0 24 24"
             fill="none"
             stroke="currentColor"
             stroke-width="1.8"
             stroke-linecap="round"
             aria-hidden="true">

            <circle cx="12" cy="12" r="4"/>

            <path d="M12 2v2M12 20v2
                     M2 12h2M20 12h2
                     M5 5l2 2M17 17l2 2
                     M5 19l2-2M17 7l2-2"/>

        </svg>

    `;


    const moonIcon = `

        <svg viewBox="0 0 24 24"
             fill="none"
             stroke="currentColor"
             stroke-width="1.8"
             stroke-linecap="round"
             aria-hidden="true">

            <path d="M21 13a9 9 0 0 1-10-10
                     A9 9 0 1 0 21 13Z"/>

        </svg>

    `;


    function initializeTheme() {

        if (document.getElementById("spThemeToggle")) {

            return;

        }


        const button = document.createElement("button");

        button.id = "spThemeToggle";

        button.type = "button";

        button.className = "sp-theme-toggle";


        function render() {

            root.dataset.spTheme = theme;


            button.innerHTML = theme === "dark"

                ? sunIcon + "<span>Light Mode</span>"

                : moonIcon + "<span>Dark Mode</span>";


            button.setAttribute(

                "aria-label",

                theme === "dark"

                    ? "Switch to light mode"

                    : "Switch to dark mode"

            );

        }


        button.addEventListener("click", () => {

            theme = theme === "dark"

                ? "light"

                : "dark";


            try {

                localStorage.setItem(KEY, theme);

            } catch (error) {

                // Theme still works without persistence.

            }

            render();

        });


        document.body.append(button);

        render();

    }


    if (document.readyState === "loading") {

        document.addEventListener(

            "DOMContentLoaded",

            initializeTheme

        );

    } else {

        initializeTheme();

    }

})();