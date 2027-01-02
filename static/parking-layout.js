(() => {

    const carIcon = `
        <svg viewBox="0 0 60 100"
             xmlns="http://www.w3.org/2000/svg">

            <rect x="8" y="18"
                  width="9" height="18"
                  rx="3" fill="#080c12"/>

            <rect x="43" y="18"
                  width="9" height="18"
                  rx="3" fill="#080c12"/>

            <rect x="8" y="68"
                  width="9" height="18"
                  rx="3" fill="#080c12"/>

            <rect x="43" y="68"
                  width="9" height="18"
                  rx="3" fill="#080c12"/>

            <rect x="12" y="4"
                  width="36" height="92"
                  rx="15" fill="currentColor"/>

            <path d="M17 29 L21 16 H39 L43 29 Z"
                  fill="#132433"/>

            <rect x="18" y="34"
                  width="24" height="30"
                  rx="4" fill="#ffffff"
                  opacity=".25"/>

            <path d="M18 70 H42 L38 79 H22 Z"
                  fill="#132433"/>

            <path d="M18 11 H25 M35 11 H42"
                  stroke="#fff9d2"
                  stroke-width="4"
                  stroke-linecap="round"/>

            <path d="M17 90 H25 M35 90 H43"
                  stroke="#ff385f"
                  stroke-width="4"
                  stroke-linecap="round"/>

        </svg>
    `;


    const panel = document.createElement("section");

    panel.className = "parking-visual-panel";

    panel.innerHTML = `

        <div class="parking-visual-header">

            <div>
                <h2>Smart Parking Layout</h2>
                <p>Locally managed parking inventory</p>
            </div>

            <span class="parking-live-badge" id="layoutStatus">
                Loading
            </span>

        </div>

        <div class="parking-layout-filters">

            <select id="layoutLocation"></select>

            
    <select id="layoutFloor"></select>

    <select id="layoutEvFilter">

        <option value="all">
            All Parking Types
        </option>

        <option value="ev">
            EV Parking Zones
        </option>

        <option value="standard">
            Standard Parking
        </option>

    </select>
    

        </div>

        <div class="parking-stat-grid">

            <div class="parking-stat">
                <span>Total Slots</span>
                <strong id="layoutTotal">0</strong>
            </div>

            <div class="parking-stat available">
                <span>Available</span>
                <strong id="layoutAvailable">0</strong>
            </div>

            <div class="parking-stat occupied">
                <span>Occupied</span>
                <strong id="layoutOccupied">0</strong>
            </div>

            <div class="parking-stat reserved">
                <span>Reserved</span>
                <strong id="layoutReserved">0</strong>
            </div>

        </div>

        <div class="parking-road">
            ← VEHICLE DRIVEWAY →
        </div>

        <div id="visualParkingSlots"
             class="visual-parking-grid">
        </div>

        <div class="parking-layout-legend">
            <span class="legend-green">Available</span>
            <span class="legend-red">Occupied</span>
            <span class="legend-yellow">Reserved</span>
        </div>

        <div id="layoutMessage"
             class="parking-selection-message">

            Select an available parking slot.

        </div>

        <small class="parking-disclaimer">

            Local prototype inventory only.
            External operator availability is not connected.

        </small>

    `;


    const bookingSelect = document.querySelector(
        'select[name="slot_id"]'
    );

    const bookingForm = bookingSelect?.closest("form");

    const mount = document.getElementById(
        "smartParkingLayout"
    );

    if (mount) {

        mount.append(panel);

    } else if (bookingForm) {

        bookingForm.before(panel);

    } else {

        return;

    }


    const locationSelect = panel.querySelector(
        "#layoutLocation"
    );

    const floorSelect = panel.querySelector(
        "#layoutFloor"
    );

    const grid = panel.querySelector(
        "#visualParkingSlots"
    );

    const message = panel.querySelector(
        "#layoutMessage"
    );

    const statusLabel = panel.querySelector(
        "#layoutStatus"
    );


    let locations = [];
    let explorerInitialLocation = new URLSearchParams(location.search).get("location");

    
    let selectedSlot = null;

    const evFilter = panel.querySelector(
        "#layoutEvFilter"
    );
    


    function getLocation() {

        return locations.find(location =>
            String(location.id) === locationSelect.value
        );

    }


    function addOption(select, value, label) {

        const option = document.createElement("option");

        option.value = value;

        option.textContent = label;

        select.append(option);

    }


    function updateFloors() {

        const previous = floorSelect.value;

        floorSelect.replaceChildren();

        addOption(floorSelect, "", "All Floors");

        const location = getLocation();

        if (!location) return;

        const floors = [...new Set(

            location.slots.map(slot =>
                slot.floor || "Floor not assigned"
            )

        )];

        floors.forEach(floor => {

            addOption(floorSelect, floor, floor);

        });

        if (floors.includes(previous)) {

            floorSelect.value = previous;

        }

    }


    function selectSlot(slot) {

        if (slot.status !== "available") return;

        if (!bookingSelect) {

            message.textContent =
                "Select this slot using the reservation form.";

            return;

        }

        const option = Array.from(
            bookingSelect.options
        ).find(item =>

            item.value === String(slot.id) &&
            !item.disabled

        );

        if (!option) {

            message.textContent =
                "This slot is not selectable in the booking form. Refresh and check availability.";

            return;

        }

        bookingSelect.value = option.value;

        bookingSelect.dispatchEvent(

            new Event("change", {
                bubbles: true
            })

        );

        selectedSlot = slot.id;

        message.textContent =
            "Selected slot: " + slot.label +
            ". Complete the reservation form below.";

        render();

        bookingSelect.scrollIntoView({

            behavior: "smooth",

            block: "center"

        });

    }


    function render() {

        grid.replaceChildren();

        const location = getLocation();

        let slots = location
            ? location.slots.filter(slot =>

                !floorSelect.value ||

                (slot.floor || "Floor not assigned")
                    === floorSelect.value

            )
            
    : [];

    if (evFilter.value === "ev") {

        slots = slots.filter(
            slot => Number(slot.ev_zone) === 1
        );

    } else if (evFilter.value === "standard") {

        slots = slots.filter(
            slot => Number(slot.ev_zone) !== 1
        );

    }

    slots.sort((a, b) =>

        String(a.label).localeCompare(
            String(b.label),
            undefined,
            { numeric: true }
        )

    );
    


        panel.querySelector("#layoutTotal").textContent =
            slots.length;


        ["available", "occupied", "reserved"].forEach(state => {

            const element =
                "#layout" +
                state[0].toUpperCase() +
                state.slice(1);

            panel.querySelector(element).textContent =
                slots.filter(slot =>
                    slot.status === state
                ).length;

        });


        if (!slots.length) {

            const empty = document.createElement("p");

            empty.textContent =
                "No locally managed parking slots have been added.";

            grid.append(empty);

            return;

        }


        slots.forEach(slot => {

            const button = document.createElement("button");

            button.type = "button";

            const state = [
                "available",
                "occupied",
                "reserved"
            ].includes(slot.status)
                ? slot.status
                : "unknown";


            button.className =
                "visual-slot " + state;

            if (selectedSlot === slot.id) {

                button.classList.add("selected");

            }

            button.disabled = state !== "available";


            const label = document.createElement("strong");

            label.textContent = slot.label;


            const image = document.createElement("div");

            image.className = "visual-car-icon";


            if (state === "occupied") {

                image.innerHTML = carIcon;

            } else if (state === "reserved") {

                image.textContent = "R";

            } else if (state === "available") {

                image.textContent = "P";

            } else {

                image.textContent = "?";

            }


            const type = document.createElement("small");

            type.textContent =
                state.toUpperCase();


            
button.append(label, image, type);

if (Number(slot.ev_zone) === 1) {

    const evBadge = document.createElement("span");

    evBadge.className = "ev-zone-badge";

    evBadge.textContent = "EV ZONE";

    button.append(evBadge);

    button.title =
        "Prototype EV-designated parking slot. Charger availability is not connected.";

}



            button.addEventListener("click", () => {

                selectSlot(slot);

            });


            grid.append(button);

        });

    }


    async function refreshLayout() {

        try {

            const response = await fetch(
                "/api/parking-layout",
                { cache: "no-store" }
            );

            if (!response.ok) {

                throw new Error("Inventory unavailable");

            }

            const data = await response.json();

            const previous = explorerInitialLocation || locationSelect.value;
            explorerInitialLocation = null;

            locations = data.locations || [];

            locationSelect.replaceChildren();


            locations.forEach(location => {

                addOption(
                    locationSelect,
                    location.id,
                    location.name
                );

            });


            if (locations.some(location =>
                String(location.id) === previous
            )) {

                locationSelect.value = previous;

            }


            updateFloors();

            const selected = locations
                .flatMap(location => location.slots)
                .find(slot => slot.id === selectedSlot);

            if (selectedSlot !== null &&
                selected?.status !== "available") {

                selectedSlot = null;

                if (bookingSelect) {
                    bookingSelect.value = "";
                }

                message.textContent =
                    "Selected slot is no longer available.";

            }

            render();

            statusLabel.textContent = "LOCAL DATA UPDATED";

        } catch (error) {

            locations = [];

            selectedSlot = null;

            locationSelect.replaceChildren();

            updateFloors();

            render();

            statusLabel.textContent = "UNAVAILABLE";

            message.textContent =
                "Unable to load parking inventory.";

        }

    }


    locationSelect.addEventListener("change", () => {

        selectedSlot = null;

        updateFloors();

        render();

    });


    floorSelect.addEventListener(
        "change",
        render
    );


    refreshLayout();

    
    evFilter.addEventListener(
        "change",
        render
    );

    setInterval(refreshLayout, 15000);
    

})();
/* =========================================
   SMARTPARK BOOKING LAYOUT RESTRUCTURE
========================================= */

(() => {

    function restructureParkingLayout() {

        const visualPanel = document.querySelector(
            ".parking-visual-panel"
        );

        const bookingSelect = document.querySelector(
            'select[name="slot_id"]'
        );

        const bookingForm = bookingSelect?.closest("form");


        if (!visualPanel || !bookingForm) {

            return;

        }


        const oldHeading = Array.from(

            document.querySelectorAll("h2, h3, h4")

        ).find(element =>

            element.textContent.trim().toLowerCase()

                === "parking slot overview"

        );


        if (!oldHeading) {

            return;

        }


        let shared = bookingForm.parentElement;


        while (shared && !shared.contains(oldHeading)) {

            shared = shared.parentElement;

        }


        if (

            !shared ||

            shared === document.body ||

            shared === document.documentElement

        ) {

            return;

        }


        let oldPanel = oldHeading;


        while (

            oldPanel.parentElement !== shared

        ) {

            oldPanel = oldPanel.parentElement;

        }


        if (oldPanel.contains(bookingForm)) {

            return;

        }


        shared.before(visualPanel);


        function synchronizeLayout() {

            const status = document.getElementById(
                "layoutStatus"
            );


            const loaded =

                status?.textContent.trim()

                === "LOCAL DATA UPDATED";


            oldPanel.classList.toggle(

                "sp-legacy-overview-hidden",

                loaded

            );


            shared.classList.toggle(

                "sp-booking-grid-upgraded",

                loaded

            );

        }


        synchronizeLayout();


        const status = document.getElementById(
            "layoutStatus"
        );


        if (status) {

            new MutationObserver(

                synchronizeLayout

            ).observe(status, {

                childList: true,

                characterData: true,

                subtree: true

            });

        }

    }


    if (document.readyState === "loading") {

        document.addEventListener(

            "DOMContentLoaded",

            restructureParkingLayout

        );

    } else {

        restructureParkingLayout();

    }

})();