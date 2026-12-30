(() => {

    function initializeMobileMenu() {

        const sidebar = Array.from(

            document.querySelectorAll(

                "aside, .sidebar, .workspace-sidebar, " +

                ".app-sidebar, .dashboard-sidebar, " +

                "[class*='sidebar']"

            )

        ).find(element =>

            element.querySelectorAll("a").length >= 3

        );


        if (!sidebar) {

            return;

        }


        document.body.classList.add(

            "sp-mobile-enhanced"

        );


        sidebar.classList.add(

            "sp-mobile-sidebar"

        );


        if (!sidebar.id) {

            sidebar.id = "spMobileSidebar";

        }


        const parent = sidebar.parentElement;


        if (parent !== document.body) {

            parent.classList.add("sp-mobile-shell");

        }


        Array.from(parent.children).forEach(child => {

            if (

                child !== sidebar &&

                (

                    child.matches(

                        "main, .workspace-main, .main-content, " +

                        ".dashboard-main, .workspace-content"

                    )

                    || child.querySelector("main")

                )

            ) {

                child.classList.add("sp-mobile-main");

            }

        });


        const toggle = document.createElement("button");


        toggle.type = "button";

        toggle.className = "sp-mobile-menu";

        toggle.setAttribute(

            "aria-label",

            "Open navigation menu"

        );

        toggle.setAttribute(

            "aria-expanded",

            "false"

        );

        toggle.setAttribute(

            "aria-controls",

            sidebar.id

        );


        const menuIcon = `

            <svg

                viewBox="0 0 24 24"

                fill="none"

                stroke="currentColor"

                stroke-width="2"

                stroke-linecap="round"

                aria-hidden="true"

            >

                <path d="M3 6h18M3 12h18M3 18h18"/>

            </svg>

        `;


        const closeIcon = `

            <svg

                viewBox="0 0 24 24"

                fill="none"

                stroke="currentColor"

                stroke-width="2"

                stroke-linecap="round"

                aria-hidden="true"

            >

                <path d="M5 5l14 14M19 5L5 19"/>

            </svg>

        `;


        toggle.innerHTML = menuIcon;


        const overlay = document.createElement("div");

        overlay.className = "sp-mobile-overlay";


        document.body.append(

            overlay,

            toggle

        );


        const mobile = window.matchMedia(

            "(max-width: 768px)"

        );


        function closeMenu(returnFocus = false) {

            document.body.classList.remove(

                "sp-mobile-nav-open"

            );


            toggle.innerHTML = menuIcon;


            toggle.setAttribute(

                "aria-expanded",

                "false"

            );


            toggle.setAttribute(

                "aria-label",

                "Open navigation menu"

            );


            sidebar.inert = mobile.matches;


            if (returnFocus && mobile.matches) {

                toggle.focus();

            }

        }


        function openMenu() {

            if (!mobile.matches) return;


            sidebar.inert = false;


            document.body.classList.add(

                "sp-mobile-nav-open"

            );


            toggle.innerHTML = closeIcon;


            toggle.setAttribute(

                "aria-expanded",

                "true"

            );


            toggle.setAttribute(

                "aria-label",

                "Close navigation menu"

            );


            sidebar.querySelector("a, button")?.focus();

        }


        toggle.addEventListener("click", () => {

            if (document.body.classList.contains(

                "sp-mobile-nav-open"

            )) {

                closeMenu(true);

            } else {

                openMenu();

            }

        });


        overlay.addEventListener(

            "click",

            () => closeMenu(true)

        );


        document.addEventListener("keydown", event => {

            if (

                event.key === "Escape" &&

                document.body.classList.contains(

                    "sp-mobile-nav-open"

                )

            ) {

                closeMenu(true);

            }

        });


        sidebar.addEventListener("click", event => {

            if (event.target.closest("a") && mobile.matches) {

                closeMenu();

            }

        });


        mobile.addEventListener(

            "change",

            () => closeMenu()

        );


        closeMenu();

    }


    if (document.readyState === "loading") {

        document.addEventListener(

            "DOMContentLoaded",

            initializeMobileMenu

        );

    } else {

        initializeMobileMenu();

    }

})();