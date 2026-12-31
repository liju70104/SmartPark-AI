
// ==========================================
// SMARTPARK 3.0 - SATELLITE MAP EDITION
// ==========================================

const $ = id => document.getElementById(id);

// ==========================================
// MAP INITIALIZATION
// ==========================================

let map = null;

if (typeof L !== "undefined") {

map = L.map("map", {
    minZoom: 3,
    maxZoom: 22,
    zoomSnap: 0.5,
    zoomDelta: 0.5
}).setView([22.5, 79.5], 5);

// Standard street map
const streetMap = L.tileLayer(
    "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
    {
        attribution: "© OpenStreetMap contributors",
        maxZoom: 19
    }
);

// Real satellite imagery

const satelliteMap = L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    {
        attribution: "Tiles © Esri and imagery providers",
        maxNativeZoom: 17,
        maxZoom: 22,
        minZoom: 3,
        keepBuffer: 4
    }
);


// Satellite map enabled by default
satelliteMap.addTo(map);

const mapLabels = L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}",
    {
        attribution: "Labels © Esri",
        maxNativeZoom: 19,
        maxZoom: 22,
        opacity: 1,
        zIndex: 500
    }
);

const placeLabels = L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
    {
        attribution: "Labels © Esri",
        maxNativeZoom: 19,
        maxZoom: 22,
        zIndex: 501
    }
);

mapLabels.addTo(map);
placeLabels.addTo(map);

map.on("baselayerchange", function (event) {
    if (event.layer === satelliteMap) {
        mapLabels.addTo(map);
        placeLabels.addTo(map);
    } else {
        map.removeLayer(mapLabels);
        map.removeLayer(placeLabels);
    }
});

// Map switching control
L.control.layers(
    {
        "Satellite View": satelliteMap,
        "Street Map": streetMap
    },
    {},
    {
        position: "topright"
    }
).addTo(map);

}

let selected = null;
let marker = null;
let accuracyCircle = null;
let pin = false;

const parkingLayer = map
    ? L.layerGroup().addTo(map)
    : { clearLayers() {} };

const status = text => {
    $("status").textContent = text;
};

// ==========================================
// BACKEND API CONNECTION
// ==========================================

async function api(url, body) {

    const response = await fetch(
        url,
        body === undefined ? {} : {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": document.querySelector(
                    'meta[name="csrf-token"]'
                ).content
            },
            body: JSON.stringify(body)
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw Error(data.error || "Request failed");
    }

    return data;
}

// ==========================================
// SELECT LOCATION
// ==========================================

// ==========================================
// ADVANCED PARKING LOCATION DETAILS
// ==========================================

async function select(place, zoom = true) {

    selected = place;

    // Remove previous map marker

    if (marker) {

        marker.remove();

    }

    // Display selected location

    if (map) marker = L.marker([

        place.lat,

        place.lon

    ]).addTo(map);

    const popup = document.createElement("strong");

    popup.textContent = place.name;

    if (marker) marker.bindPopup(popup).openPopup();

    if (zoom && map) {

        map.setView(

            [place.lat, place.lon],

            17

        );

    }

    // Enable nearby parking discovery

    $("near").disabled = false;

    // Allow registration for mapped parking only

    $("facility").textContent = place.osm

        ? place.name

        : "Discover and select a mapped parking facility.";

    $("startSession").disabled = !place.osm;

    const container = $("selected");

    container.replaceChildren();

    // Parking location name

    const title = document.createElement("h3");

    title.textContent = place.name;

    container.append(title);

    // Address

    const address = document.createElement("p");

    address.className = "location-address";

    address.textContent =

        place.address || "Retrieving nearby address...";

    container.append(address);

    // Actual coordinates

    const coordinates = document.createElement("p");

    coordinates.className = "location-coordinates";

    coordinates.textContent =

        `Latitude: ${Number(place.lat).toFixed(6)} | ` +

        `Longitude: ${Number(place.lon).toFixed(6)}`;

    container.append(coordinates);

    // Additional location details

    const extraDetails = document.createElement("div");

    extraDetails.className = "extra-location-details";

    container.append(extraDetails);

    // Operator availability status

    const availability = document.createElement("p");

    availability.className = "availability-badge";

    availability.textContent =

        "Live operator availability unavailable";

    container.append(availability);

    // Location action buttons

    const actions = document.createElement("div");

    actions.className = "location-action-buttons";

    // Google Maps directions

    const directions = document.createElement("a");

    directions.className = "location-action";

    directions.href =

        `https://www.google.com/maps/dir/?api=1&destination=${place.lat},${place.lon}`;

    directions.target = "_blank";

    directions.rel = "noopener noreferrer";

    directions.textContent = "Get Directions";

    actions.append(directions);

    // View original parking data

    if (place.osm) {

        const source = document.createElement("a");

        source.className = "location-action";

        source.href = place.osm;

        source.target = "_blank";

        source.rel = "noopener noreferrer";

        source.textContent = "View Map Source";

        actions.append(source);

        // Navigate directly to vehicle registration

        const registration =
            document.createElement("button");

        registration.textContent = "Register Parking";

        registration.onclick = () => {

            location.hash = "sessions";

        };

        actions.append(registration);

    }

    container.append(actions);

    // Retrieve nearest mapped address

    try {

        const data = await api(

            `/api/reverse-location?lat=${place.lat}&lon=${place.lon}`

        );

        // Prevent old requests from replacing
        // newly selected location information

        if (selected !== place) return;

        if (

            !place.address ||

            place.address === "Address not mapped" ||

            place.address === "Address not verified"

        ) {

            place.address =

                "Nearby mapped address: " +

                data.display_name;

            address.textContent = place.address;

        }

        const details = [

            ["Road", data.road],

            ["Area", data.area],

            ["City", data.city],

            ["District", data.district],

            ["State", data.state],

            ["PIN Code", data.pincode]

        ];

        details.forEach(([label, value]) => {

            if (!value) return;

            const row = document.createElement("p");

            row.textContent = `${label}: ${value}`;

            extraDetails.append(row);

        });

        const note = document.createElement("p");

        note.textContent =

            "Address source: nearest mapped location. " +

            "Operator address not independently verified.";

        note.className = "location-source-note";

        extraDetails.append(note);

    } catch (error) {

        if (selected !== place) return;

        const note = document.createElement("p");

        note.textContent = "Nearby address lookup unavailable.";

        extraDetails.append(note);

    }
}

// ==========================================
// DISPLAY SEARCH AND PARKING RESULTS
// ==========================================

// ==========================================
// DISPLAY LOCATION AND PARKING RESULTS
// ==========================================

function show(items, parking = false) {

    $("results").replaceChildren();

    parkingLayer.clearLayers();

    for (const place of items) {

        const box = document.createElement("article");

        box.className = "result";

        // Parking name

        const title = document.createElement("strong");

        title.textContent = place.name;

        // Parking address

        const description = document.createElement("p");

        description.textContent =
            place.address || "Address unavailable";

        box.append(title, description);

        if (parking) {

            const meta = document.createElement("p");

            const distance =
                place.distance_m != null

                    ? (place.distance_m / 1000).toFixed(2)
                      + " km"

                    : "Unknown";

            meta.textContent =

                `Distance: ${distance} · ` +

                `Mapped capacity: ${place.capacity || "Unknown"} · ` +

                `Access: ${place.access || "Unknown"} · ` +

                `Fee tag: ${place.fee || "Unknown"} · ` +

                "Live availability: unavailable";

            box.append(meta);

            // Create parking marker

            if (map) {

            const parkingMarker = L.circleMarker(

                [place.lat, place.lon],

                {

                    color: "#ffffff",

                    fillColor: "#089b86",

                    fillOpacity: 0.95,

                    weight: 2,

                    radius: 8

                }

            ).addTo(parkingLayer);

            // Show actual mapped parking name

            if (

                place.name &&

                place.name !== "Unnamed mapped parking"

            ) {

                const label =
                    document.createElement("span");

                label.textContent = place.name;

                parkingMarker.bindTooltip(label, {

                    direction: "top",

                    offset: [0, -6],

                    permanent: false,

                    className: "parking-map-label"

                });

            }

            // Select parking by clicking marker

            parkingMarker.on("click", () => {

                select(place, false);

            });

            }

        }

        // Select location button

        const button = document.createElement("button");

        button.textContent = "Select";

        button.onclick = () => {

            select(place);

        };

        box.append(button);

        $("results").append(box);

    }

}

$("search").onsubmit = async event => {

    event.preventDefault();

    const button = event.target.querySelector("button");

    button.disabled = true;

    status("Searching locations across India...");

    try {

        const items = await api(
            "/api/locations?q=" +
            encodeURIComponent($("q").value)
        );

        show(items);

        status(items.length + " mapped locations found");

    } catch (error) {

        status(error.message);

    } finally {

        button.disabled = false;
    }
};

// ==========================================
// MANUAL MAP PIN SELECTION
// ==========================================

$("pin").onclick = () => {

    pin = true;

    status("Click anywhere on the map to select a location.");
};

map?.on("click", event => {

    if (!pin) return;

    pin = false;

    select({
        name: "Manually selected point",
        address: "Address not verified",
        lat: event.latlng.lat,
        lon: event.latlng.lng
    }, false);

    status("Location selected. Discover nearby parking.");
});

// ==========================================
// GPS LOCATION WITH ACCURACY VALIDATION
// ==========================================

$("gps").onclick = () => {

    if (!navigator.geolocation) {

        return status("Geolocation is not supported.");
    }

    status("Detecting your current location...");

    navigator.geolocation.getCurrentPosition(

        position => {

            const {
                latitude: lat,
                longitude: lon,
                accuracy
            } = position.coords;

            if (accuracyCircle) {
                accuracyCircle.remove();
            }

            if (accuracy > 500) {

                status(
                    `Approximate location only ` +
                    `(±${Math.round(accuracy)} m). ` +
                    "Please search or select your location manually."
                );

                return;
            }

            accuracyCircle = L.circle(
                [lat, lon],
                {
                    radius: accuracy,
                    color: "#22d3ee",
                    fillColor: "#22d3ee",
                    fillOpacity: 0.15
                }
            ).addTo(map);

            select({
                name: "Device location",
                address: "Address not verified",
                lat,
                lon
            });

            status(
                `Location detected. Accuracy: ` +
                `±${Math.round(accuracy)} metres`
            );
        },

        () => {

            status(
                "Location unavailable. Use search or manual pin."
            );
        },

        {
            enableHighAccuracy: true,
            maximumAge: 0,
            timeout: 20000
        }
    );
};

// ==========================================
// NEARBY PARKING DISCOVERY
// ==========================================

$("near").onclick = async () => {

    if (!selected) return;

    const button = $("near");

    button.disabled = true;

    status("Discovering nearby mapped parking areas...");

    try {

        const items = await api(
            `/api/parking?lat=${selected.lat}&lon=${selected.lon}`
        );

        show(items, true);

        status(
            items.length +
            " mapped parking areas found. " +
            "Access and availability not verified."
        );

    } catch (error) {

        status(error.message);

    } finally {

        button.disabled = false;
    }
};

// ==========================================
// VEHICLE PARKING REGISTRATION
// ==========================================


$("register").onsubmit = async event => {

    event.preventDefault();

    if (!selected || !selected.osm) {

        return alert(
            "Select a mapped parking facility first."
        );
    }

    const button = $("startSession");

    button.disabled = true;

    button.textContent = "Starting session...";

    try {

        const result = await api("/api/sessions", {

            place: selected.name,

            address: selected.address,

            osm: selected.osm,

            vehicle: $("vehicle").value,

            vehicle_type: $("vehicleType").value,

            rate: $("rate").value,

            authorized: $("authorized").checked
        });

        alert(result.message);

        event.target.reset();

        await refresh();

    } catch (error) {

        alert(error.message);

    } finally {

        button.disabled = !selected || !selected.osm;

        button.textContent = "Start Parking Session";
    }
};

// ==========================================
// PARKING RECORDS AND BILLING
// ==========================================

// ==========================================
// SMARTPARK - ADMIN ANALYTICS ENGINE
// ==========================================

function renderAnalytics(rows) {

    const total = rows.length;

    const active = rows.filter(

        r => r.status === "active"

    ).length;

    const completed = rows.filter(

        r => r.finish != null

    ).length;

    const unpaid = rows.filter(

        r => r.status === "unpaid"

    ).length;

    const simulated = rows.filter(

        r => r.status === "simulated"

    );

    const totalBills = rows

        .filter(r => r.finish != null)

        .reduce(

            (sum, r) => sum + Number(r.amount || 0),

            0

        );

    const simulatedAmount = simulated.reduce(

        (sum, r) => sum + Number(r.amount || 0),

        0

    );

    // Update dashboard cards

    $("totalSessions").textContent = total;

    $("activeSessions").textContent = active;

    $("completedSessions").textContent = completed;

    $("unpaidSessions").textContent = unpaid;

    $("totalBills").textContent =
        "₹" + totalBills.toFixed(2);

    $("simulatedAmount").textContent =
        "₹" + simulatedAmount.toFixed(2);

    // Session status chart

    drawAnalyticsBars("sessionChart", [

        {
            label: "Active",
            value: active,
            color: "#22d3ee"
        },

        {
            label: "Unpaid",
            value: unpaid,
            color: "#fbbf24"
        },

        {
            label: "Simulated",
            value: simulated.length,
            color: "#55e6cf"
        },

        {
            label: "Test gateway completed",
            value: rows.filter(
                r => r.status === "paid"
            ).length,
            color: "#a78bfa"
        }

    ]);

    // Vehicle type distribution

    const types = {};

    rows.forEach(record => {

        const type =
            record.vehicle_type || "Unspecified";

        types[type] = (types[type] || 0) + 1;

    });

    drawAnalyticsBars(

        "vehicleChart",

        Object.entries(types).map(([label, value]) => ({

            label: label,

            value: value,

            color: "#55e6cf"

        }))

    );
}


// ==========================================
// DYNAMIC ANALYTICS CHARTS
// ==========================================

function drawAnalyticsBars(containerId, data) {

    const container = $(containerId);

    container.replaceChildren();

    const total = data.reduce(

        (sum, item) => sum + item.value,

        0

    );

    if (total === 0) {

        const empty = document.createElement("p");

        empty.textContent = "No session data available.";

        container.append(empty);

        return;
    }

    data.forEach(item => {

        const percentage =
            (item.value / total) * 100;

        const chartRow =
            document.createElement("div");

        chartRow.className = "chart-row";

        const label =
            document.createElement("div");

        label.className = "chart-label";

        label.textContent =

            `${item.label}: ${item.value} ` +

            `(${percentage.toFixed(1)}%)`;

        const track =
            document.createElement("div");

        track.className = "chart-track";

        const bar =
            document.createElement("div");

        bar.className = "chart-fill";

        bar.style.width = `${percentage}%`;

        bar.style.background = item.color;

        track.append(bar);

        chartRow.append(label, track);

        container.append(chartRow);

    });
}

// ==========================================
// SMARTPARK - PARKING HISTORY SYSTEM
// ==========================================

let historyRecords = [];

// Load records from existing database API

function loadHistory(rows) {

    historyRecords = rows;

    renderHistory();

}


// ==========================================
// APPLY SEARCH AND FILTERS
// ==========================================

function getFilteredHistory() {

    const query = $("historySearch")
        .value.trim().toLowerCase();

    const status = $("statusFilter").value;

    const vehicleType = $("vehicleFilter").value;

    return historyRecords.filter(record => {

        const searchText = [

            record.id,

            record.vehicle,

            record.place,

            record.payment_id

        ].join(" ").toLowerCase();

        const searchMatch =
            searchText.includes(query);

        const statusMatch =

            status === "all" ||

            record.status === status;

        const vehicleMatch =

            vehicleType === "all" ||

            (record.vehicle_type || "Unspecified")
                === vehicleType;

        return (

            searchMatch &&

            statusMatch &&

            vehicleMatch

        );

    });
}


// ==========================================
// DATE AND TIME FORMATTING
// ==========================================

function historyDate(timestamp) {

    if (timestamp == null) return "—";

    return new Date(

        timestamp * 1000

    ).toLocaleString("en-IN", {

        timeZone: "Asia/Kolkata"

    });
}


// ==========================================
// DISPLAY PARKING HISTORY
// ==========================================

function renderHistory() {

    const rows = getFilteredHistory();

    const body = $("historyBody");

    body.replaceChildren();

    $("historyCount").textContent =

        `${rows.length} of ${historyRecords.length} records`;

    if (rows.length === 0) {

        const row = document.createElement("tr");

        const cell = document.createElement("td");

        cell.colSpan = 9;

        cell.textContent =
            "No matching parking records found.";

        row.append(cell);

        body.append(row);

        return;

    }

    rows.forEach(record => {

        const row = document.createElement("tr");

        const values = [

            "#" + record.id,

            record.vehicle,

            record.vehicle_type || "Unspecified",

            record.place,

            historyDate(record.start),

            historyDate(record.finish),

            record.amount == null

                ? "Pending"

                : `₹${Number(record.amount).toFixed(2)}`

        ];

        values.forEach(value => {

            const cell = document.createElement("td");

            cell.textContent = value;

            row.append(cell);

        });

        // Payment status

        const statusCell =
            document.createElement("td");

        const badge = document.createElement("span");

        badge.className =

            "session-status " + record.status;

        badge.textContent =

            record.status === "simulated"

                ? "SIMULATED"

                : record.status.toUpperCase();

        statusCell.append(badge);

        row.append(statusCell);

        // Invoice download

        const invoiceCell =
            document.createElement("td");

        if (record.status !== "active") {

            const link =
                document.createElement("a");

            link.href =

                `/api/sessions/${record.id}/pdf`;

            link.textContent = "PDF";

            invoiceCell.append(link);

        } else {

            invoiceCell.textContent = "Pending";

        }

        row.append(invoiceCell);

        body.append(row);

    });
}


// ==========================================
// SEARCH AND FILTER EVENTS
// ==========================================

$("historySearch").addEventListener(

    "input",

    renderHistory

);

$("statusFilter").addEventListener(

    "change",

    renderHistory

);

$("vehicleFilter").addEventListener(

    "change",

    renderHistory

);

$("clearFilters").onclick = () => {

    $("historySearch").value = "";

    $("statusFilter").value = "all";

    $("vehicleFilter").value = "all";

    renderHistory();

};


// ==========================================
// CSV REPORT EXPORT
// ==========================================

$("exportCSV").onclick = () => {

    const rows = getFilteredHistory();

    if (rows.length === 0) {

        alert("No records available to export.");

        return;

    }

    const columns = [

        "Session ID",

        "Vehicle Number",

        "Vehicle Type",

        "Parking Location",

        "Entry Time IST",

        "Exit Time IST",

        "Hourly Rate INR",

        "Bill Amount INR",

        "Status",

        "Payment Reference"

    ];

    const records = rows.map(record => [

        record.id,

        record.vehicle,

        record.vehicle_type || "Unspecified",

        record.place,

        historyDate(record.start),

        historyDate(record.finish),

        record.rate,

        record.amount ?? "",

        record.status,

        record.payment_id || ""

    ]);

    // Escape CSV fields and prevent
    // spreadsheet formula interpretation

    function escapeCSV(value) {

        let text = String(value ?? "");

        if (/^[\s]*[=+\-@]/.test(text)) {

            text = "'" + text;

        }

        return '"' + text.replace(/"/g, '""') + '"';

    }

    const csv = [columns, ...records]

        .map(row => row.map(escapeCSV).join(","))

        .join("\r\n");

    const blob = new Blob(

        ["\uFEFF", csv],

        {
            type: "text/csv;charset=utf-8;"
        }

    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;

    link.download =

        "SmartPark_Parking_Report_" +

        new Date().toISOString().slice(0, 10) +

        ".csv";

    document.body.appendChild(link);

    link.click();

    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);

};

// ==========================================
// SMARTPARK - SESSION AND PAYMENT DASHBOARD
// ==========================================

async function refresh() {

    try {

        const rows = await api("/api/sessions");
renderAnalytics(rows);
loadHistory(rows);
        $("records").replaceChildren();

        // Empty session state

        if (rows.length === 0) {

            $("records").textContent =
                "No parking sessions available.";

            return;
        }

        // Display parking records

        for (const record of rows) {

            const element = document.createElement("div");

            element.className = "record";

            // Session header

            const heading = document.createElement("h3");

            heading.textContent =
                `Session #${record.id} · ${record.vehicle}`;

            element.append(heading);

            // Parking location

            const location = document.createElement("p");

            location.textContent =
                `Parking: ${record.place} | ` +
                `${record.vehicle_type || "Unspecified"}`;

            element.append(location);

            // Entry date and time

            const entry = document.createElement("p");

            entry.textContent =
                "Entry: " +
                new Date(
                    record.start * 1000
                ).toLocaleString("en-IN");

            element.append(entry);

            // Session status

            const badge = document.createElement("span");

            badge.className =
                "session-status " + record.status;

            badge.textContent =
                record.status === "simulated"

                    ? "PAYMENT SIMULATED"

                    : record.status.toUpperCase();

            element.append(badge);

            // ==========================================
            // ACTIVE PARKING SESSION
            // ==========================================

            if (record.status === "active") {

                const timer = document.createElement("div");

                timer.className = "live-timer";

                timer.dataset.start = record.start;

                timer.dataset.rate = record.rate;

                element.append(timer);

                const exitButton =
                    document.createElement("button");

                exitButton.textContent =
                    "End & Generate Bill";

                exitButton.onclick = async () => {

                    exitButton.disabled = true;

                    try {

                        await api(

                            `/api/sessions/${record.id}/bill`,

                            {}

                        );

                        await refresh();

                    } catch (error) {

                        alert(error.message);

                        exitButton.disabled = false;
                    }
                };

                

                if (record.booking_id != null) {

                    const gateMessage =
                        document.createElement("p");

                    gateMessage.textContent =

                        "QR booking active. Complete exit through Admin Gate Control.";

                    gateMessage.style.color = "#55ead8";

                    element.append(gateMessage);

                } else {

                    element.append(exitButton);

                }



            } else {

                // ==========================================
                // COMPLETED PARKING BILL
                // ==========================================

                const bill = document.createElement("div");

                bill.className = "bill-summary";

                const label = document.createElement("p");

                label.textContent = "TOTAL PARKING BILL";

                const amount = document.createElement("h2");

                amount.textContent =
                    `₹${Number(record.amount).toFixed(2)}`;

                bill.append(label, amount);

                element.append(bill);

                // Exit time

                if (record.finish) {

                    const exit = document.createElement("p");

                    exit.textContent =
                        "Exit: " +
                        new Date(
                            record.finish * 1000
                        ).toLocaleString("en-IN");

                    element.append(exit);
                }

                // Download PDF

                const pdf = document.createElement("a");

                pdf.className = "pdf-button";

                pdf.href =
                    `/api/sessions/${record.id}/pdf`;

                pdf.textContent = "Download PDF Invoice";

                element.append(pdf);

                // ==========================================
                // DIGITAL CHECKOUT SIMULATION
                // ==========================================

                if (record.status === "unpaid") {

                    const checkout =
                        document.createElement("div");

                    checkout.className = "checkout-panel";

                    const title =
                        document.createElement("h3");

                    title.textContent = "Digital Checkout";

                    checkout.append(title);

                    const note =
                        document.createElement("p");

                    note.textContent =
                        "Demo payment only. No real money transfer.";

                    checkout.append(note);

                    const buttons =
                        document.createElement("div");

                    buttons.className = "payment-methods";

                    ["UPI", "Card"].forEach(method => {

                        const payButton =
                            document.createElement("button");

                        payButton.className = "payment-option";

                        payButton.textContent =
                            method === "UPI"

                                ? "UPI Simulation"

                                : "Card Simulation";

                        payButton.onclick = async () => {

                            const approved = confirm(

                                "Simulate " + method +
                                " payment of ₹" +
                                record.amount +
                                "?\nNo money will be transferred."

                            );

                            if (!approved) return;

                            payButton.disabled = true;

                            payButton.textContent =
                                "Processing...";

                            try {

                                const result = await api(

                                    `/api/sessions/${record.id}/simulate-payment`,

                                    {
                                        method: method
                                    }

                                );

                                alert(

                                    "Payment simulation successful!\n\n" +

                                    "Method: " + result.method +

                                    "\nAmount: ₹" + result.amount +

                                    "\nReference: " +

                                    result.reference +

                                    "\nNo real money transferred."

                                );

                                await refresh();

                            } catch (error) {

                                alert(error.message);

                                payButton.disabled = false;

                                payButton.textContent =
                                    method + " Simulation";

                            }

                        };

                        buttons.append(payButton);

                    });

                    checkout.append(buttons);

                    element.append(checkout);

                }

                // ==========================================
                // SUCCESSFUL PAYMENT SIMULATION
                // ==========================================

                if (record.status === "simulated") {

                    const success =
                        document.createElement("div");

                    success.className = "payment-success";

                    const successTitle =
                        document.createElement("h3");

                    successTitle.textContent =
                        "Payment Simulation Successful";

                    const reference =
                        document.createElement("p");

                    reference.textContent =
                        "Reference: " + record.payment_id;

                    const information =
                        document.createElement("p");

                    information.textContent =
                        "No real money was transferred.";

                    success.append(

                        successTitle,

                        reference,

                        information

                    );

                    element.append(success);
                }
            }

            $("records").append(element);

        }

        tick();

    } catch (error) {

        $("records").textContent = error.message;
    }
}


// ==========================================
// REAL-TIME PARKING TIMER
// ==========================================


function tick() {

    document.querySelectorAll("[data-start]")
        .forEach(element => {

            const seconds = Math.max(
                0,
                Math.floor(Date.now() / 1000) -
                Number(element.dataset.start)
            );

            const hours = Math.floor(seconds / 3600);

            const minutes =
                Math.floor(seconds / 60) % 60;

            const remainingSeconds = seconds % 60;

            const hourlyRate =
                Number(element.dataset.rate || 0);

            const billableHours = Math.max(
                1,
                Math.ceil(seconds / 3600)
            );

            const estimatedAmount =
                billableHours * hourlyRate;

            element.textContent =
                `${hours}h ${minutes}m ${remainingSeconds}s` +
                ` | Estimated charge: ₹${estimatedAmount}`;
        });
}


// Update timer every second
setInterval(tick, 1000);

// Load existing parking records
refresh();


// ==========================================
// SMARTPARK 4.0 - SIDEBAR NAVIGATION
// ==========================================

const pages = {

    analytics: "Overview",

    explore: "Find parking",

    sessions: "Parking operations",

    history: "History & reports",

    profile: "My profile"

};


function navigate() {

    const requestedPage = location.hash.slice(1);

    const id = Object.hasOwn(pages, requestedPage)
        ? requestedPage
        : "analytics";


    // Display currently selected page

    for (const key of Object.keys(pages)) {

        document.getElementById(key).hidden =
            key !== id;

    }


    // Highlight active sidebar menu

    for (
        const link of
        document.querySelectorAll("[data-view]")
    ) {

        const active = link.dataset.view === id;

        link.classList.toggle("active", active);

        if (active) {

            link.setAttribute("aria-current", "page");

        } else {

            link.removeAttribute("aria-current");

        }

    }


    // Update page title

    $("pageTitle").textContent = pages[id];


    // Fix Leaflet map sizing after navigation

    if (id === "explore" && map) {

        requestAnimationFrame(() => {

            map.invalidateSize();

        });

    }

    window.scrollTo(0, 0);

}


window.addEventListener("hashchange", navigate);

navigate();


// ==========================================
// LIVE DATE AND TIME
// ==========================================

function clock() {

    const now = new Date();

    $("currentDate").textContent =
        now.toLocaleDateString("en-IN", {

            timeZone: "Asia/Kolkata",

            day: "numeric",

            month: "short",

            year: "numeric"

        });


    $("currentTime").textContent =
        now.toLocaleTimeString("en-IN", {

            timeZone: "Asia/Kolkata",

            hour: "2-digit",

            minute: "2-digit"

        });

}

clock();

setInterval(clock, 1000);


// ==========================================
// USER PROFILE UPDATE
// ==========================================

$("profileForm").onsubmit = async event => {

    event.preventDefault();

    const name = $("profileName").value.trim();

    const message = $("profileStatus");

    if (!name) {

        message.textContent =
            "Please enter your name.";

        return;

    }

    try {

        const data = await api("/api/profile", {

            name: name

        });

        $("profileHeading").textContent = data.name;

        const banner =
            document.querySelector(".overview-banner h2");

        if (banner) {

            banner.textContent = "Welcome, " + data.name;

        }

        document.querySelectorAll(
            ".avatar, .profile-avatar"
        ).forEach(avatar => {

            avatar.textContent =
                data.name.charAt(0).toUpperCase();

        });

        message.textContent =
            "Profile updated successfully.";

    } catch (error) {

        message.textContent = error.message;

    }

};


// ==========================================
// MAP PROVIDER UNAVAILABLE HANDLING
// ==========================================

if (!map) {

    $("map").textContent =
        "Map provider unavailable. Local records remain accessible.";

    if ($("gps")) {

        $("gps").disabled = true;

    }

    if ($("pin")) {

        $("pin").disabled = true;

    }

}

