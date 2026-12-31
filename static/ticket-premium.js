(() => {

    function initializeTicket() {

        document.body.classList.add(

            "sp-digital-ticket-page"

        );


        if (document.querySelector(".sp-ticket-actions")) {

            return;

        }


        const actions = document.createElement("div");

        actions.className = "sp-ticket-actions";


        actions.innerHTML = `

            <a href="/bookings"
               class="sp-ticket-back">

                Back to My Bookings

            </a>


            <button
                type="button"
                class="sp-ticket-print">

                <svg

                    viewBox="0 0 24 24"

                    fill="none"

                    stroke="currentColor"

                    stroke-width="1.7"

                    aria-hidden="true"

                >

                    <path d="M6 9V3h12v6"/>

                    <rect x="3" y="9"

                          width="18" height="9"

                          rx="2"/>

                    <path d="M6 15h12v6H6z"/>

                    <path d="M17 12h1"/>

                </svg>

                Print / Save PDF

            </button>

        `;


        actions.querySelector(
            ".sp-ticket-print"
        ).addEventListener("click", () => {

            window.print();

        });


        const container =

            document.querySelector("main")

            || document.querySelector(".ticket-container")

            || document.body;


        container.append(actions);

    }


    if (document.readyState === "loading") {

        document.addEventListener(

            "DOMContentLoaded",

            initializeTicket

        );

    } else {

        initializeTicket();

    }

})();
/* Identify actual ticket sections for print alignment */

(() => {

    function findLabel(text) {

        return Array.from(

            document.querySelectorAll(
                "span, small, label, dt, div, p, strong"
            )

        ).find(element =>

            element.textContent.trim().toLowerCase()

                === text.toLowerCase()

        );

    }


    function commonParent(elements) {

        const valid = elements.filter(Boolean);

        if (!valid.length) return null;


        let parent = valid[0];


        while (parent) {

            if (valid.every(item =>
                parent.contains(item)
            )) {

                return parent;

            }

            parent = parent.parentElement;

        }

        return null;

    }


    function preparePrintLayout() {

        const heading = Array.from(

            document.querySelectorAll("h1, h2, h3")

        ).find(element =>

            element.textContent.trim().toLowerCase()

                === "digital parking pass"

        );


        const qr = document.querySelector(

            'img[src*="/qr"]'

        );


        const labels = [

            "Parking Location",

            "Parking Address",

            "Vehicle Number",

            "Reserved Slot",

            "Parking Duration",

            "Estimated Amount"

        ].map(findLabel).filter(Boolean);


        const details = commonParent(labels);


        const card = commonParent([

            heading,

            qr,

            ...labels

        ]);


        if (card &&

            card !== document.body &&

            card !== document.documentElement) {

            card.classList.add("sp-print-pass");

        }


        if (details &&

            details !== card &&

            details !== document.body &&

            details !== document.documentElement) {

            details.classList.add("sp-print-details");

        }


        if (qr) {

            qr.classList.add("sp-print-qr");

            if (qr.parentElement !== card) {

                qr.parentElement.classList.add(

                    "sp-print-qr-container"

                );

            }

        }

    }


    window.addEventListener(

        "beforeprint",

        preparePrintLayout

    );


    if (document.readyState === "loading") {

        document.addEventListener(

            "DOMContentLoaded",

            preparePrintLayout

        );

    } else {

        preparePrintLayout();

    }

})();