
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

/* Loaded by app.js via the installer, before the original registration handler.
   All external/map data is rendered with textContent. No external booking is implied. */
let searchOrigin = null, discoveryVersion = 0, inventory = [], managed = [], searchMatches = [];
let pins = new Map(), savedOnly = false, directoryVisible = false;
const explorerT = (en, ta) => {
    try { return localStorage.getItem("smartpark-language") === "ta" ? ta : en; } catch (_) { return en; }
};
const eNode = (tag, text, cls) => {
    const e = document.createElement(tag);
    if (text != null) e.textContent = text;
    if (cls) e.className = cls;
    return e;
};
const eButton = (text, handler, cls="secondary") => {
    const b=eNode("button", text, cls); b.type="button"; b.onclick=handler; return b;
};
const eLink=(text,href,external=false)=>{
    const a=eNode("a",text,"explorer-action"); a.href=href;
    if(external){a.target="_blank";a.rel="noopener noreferrer";}
    return a;
};
const canonical = value => {
    const m=String(value||"").match(/^https?:\/\/(?:www\.)?openstreetmap\.org\/(node|way|relation)\/(\d+)\/?$/i);
    return m ? m[1]+"/"+m[2] : "";
};
const keyOf=p=>p.managed ? "managed:"+p.managed.id : "osm:"+canonical(p.osm);
const coordsOf=p=>p.lat!=null&&p.lon!=null&&Number.isFinite(Number(p.lat))&&Number.isFinite(Number(p.lon));
const radius=()=>Number($("explorerRadius").value);
const vehicleFilter=()=> $("explorerVehicle").value;
const currentUser = document.getElementById("explore")?.dataset.userId || "local";
const favoriteKey="smartpark-explorer-favorites:"+currentUser;
let favorites=new Set();
try { favorites=new Set(JSON.parse(localStorage.getItem(favoriteKey)||"[]")); } catch(_) {}
function toggleFavorite(p){
    const key=keyOf(p);
    favorites.has(key)?favorites.delete(key):favorites.add(key);
    try{localStorage.setItem(favoriteKey,JSON.stringify([...favorites]));}catch(_){}
    renderExplore();
}
function availableSlots(p){
    const type=vehicleFilter();
    return (p.managed?.slots||[]).filter(s=>s.status==="available"&&
        (!type || s.vehicle_type===type || (type==="EV"&&Number(s.ev_zone)===1)));
}
function km(p){return p.distance_m==null ? explorerT("Distance unknown","தூரம் தெரியவில்லை") : (Number(p.distance_m)/1000).toFixed(2)+" km";}
function selectOrigin(place){
    if(!coordsOf(place)) return;
    searchOrigin=place; selected=null; searchMatches=[]; directoryVisible=false;
    $("facility").textContent=explorerT("Select a mapped parking facility first.","முதலில் parking இடத்தை தேர்வு செய்யவும்.");
    $("startSession").disabled=true;
    if(marker) marker.remove();
    if(map){
        marker=L.marker([Number(place.lat),Number(place.lon)]).addTo(map);
        marker.bindPopup(eNode("strong",place.name));
        map.setView([Number(place.lat),Number(place.lon)],14);
    }
    $("selected").replaceChildren(eNode("h3",place.name),eNode("p",place.address||""));
    $("near").disabled=false;
    discover();
}
function isMapped(p){return !!canonical(p.osm);}
function selectParking(p,zoom=true){
    selected=p;
    $("facility").textContent=isMapped(p)&&!p.managed?p.name:explorerT("Select a mapped parking facility first.","முதலில் parking இடத்தை தேர்வு செய்யவும்.");
    $("startSession").disabled=!(isMapped(p)&&!p.managed);
    const c=$("selected");
    c.replaceChildren(eNode("h3",p.name),eNode("p",p.address||explorerT("Address not mapped","முகவரி இல்லை")));
    c.append(eNode("p",km(p)+" · "+explorerT("Straight-line distance","நேர்கோட்டு தூரம்")));
    if(p.managed){
        c.append(eNode("span",explorerT("SmartPark managed","SmartPark நிர்வாகம்"),"explorer-badge managed"));
        c.append(eNode("p",availableSlots(p).length+" "+explorerT("available matching slots","காலியாக உள்ள slots")+" · ₹"+p.managed.hourly_rate+"/hr"));
    }else{
        c.append(eNode("span",explorerT("Live availability unknown","Live availability தெரியவில்லை"),"explorer-badge unknown"));
        for(const [label,val] of [[explorerT("Mapped capacity","வரைபட capacity"),p.capacity],[explorerT("Access","அணுகல்"),p.access],[explorerT("Fee tag","கட்டண தகவல்"),p.fee],[explorerT("Parking type","Parking வகை"),p.parking_type],[explorerT("Opening hours (mapped)","நேரம் (வரைபடம்)"),p.opening_hours]]){
            if(val!=null&&val!=="") c.append(eNode("p",label+": "+val));
        }
    }
    const actions=eNode("div",null,"explorer-actions");
    if(coordsOf(p)){
        actions.append(eLink(explorerT("Get directions","வழி பார்க்க"),"https://www.google.com/maps/dir/?api=1&destination="+encodeURIComponent(p.lat+","+p.lon),true));
        if(map&&zoom) map.setView([Number(p.lat),Number(p.lon)],16);
        pins.get(keyOf(p))?.openTooltip?.();
    }
    if(isMapped(p)) actions.append(eLink(explorerT("View map source","Map source பார்க்க"),p.osm,true));
    if(p.managed){
        const a=availableSlots(p);
        if(a.length) actions.append(eLink(explorerT("Choose slot & book","Slot தேர்வு செய்து பதிவு செய்ய"),"/bookings?location="+encodeURIComponent(p.managed.id)));
    }else if(isMapped(p)){
        actions.append(eButton(explorerT("Track external parking","வெளிப்புற parking பதிவு"),()=>{
            location.hash="sessions";$("externalTracker").open=true;
        }));
    }
    c.append(actions);
}
function parkingCard(p){
    const card=eNode("article",null,"explorer-card");
    const top=eNode("div",null,"explorer-card-top");
    top.append(eNode("span",p.managed?explorerT("Managed parking","Managed parking"):explorerT("Mapped parking","Map parking"),"explorer-badge "+(p.managed?"managed":"unknown")));
    const star=eButton(favorites.has(keyOf(p))?"★":"☆",()=>toggleFavorite(p),"explorer-star");
    star.setAttribute("aria-label",favorites.has(keyOf(p))?"Remove favourite":"Save favourite"); top.append(star);
    card.append(top,eNode("h3",p.name),eNode("p",p.address||explorerT("Address not mapped","முகவரி இல்லை")),eNode("strong",km(p)));
    if(p.managed){
        card.append(eNode("p",availableSlots(p).length+" "+explorerT("matching available slots","காலியான slots")+" · ₹"+p.managed.hourly_rate+"/hr"));
    }else{
        card.append(eNode("p",explorerT("Live availability unknown","Live availability தெரியவில்லை")));
        if(p.capacity!=null&&p.capacity!=="")card.append(eNode("p",explorerT("Mapped capacity","Map capacity")+": "+p.capacity));
    }
    const actions=eNode("div",null,"explorer-actions");
    actions.append(eButton(explorerT("View details","விவரங்கள்"),()=>selectParking(p)));
    if(p.managed&&availableSlots(p).length)actions.append(eLink(explorerT("Choose slot","Slot தேர்வு"),"/bookings?location="+encodeURIComponent(p.managed.id)));
    if(coordsOf(p)) actions.append(eLink(explorerT("Directions","வழி"),"https://www.google.com/maps/dir/?api=1&destination="+encodeURIComponent(p.lat+","+p.lon),true));
    card.append(actions);return card;
}
function mergeResults(){
    const keyed=new Map();
    for(const p of inventory){const k=canonical(p.osm);if(k&&coordsOf(p))keyed.set(k,p);}
    const results=[],matched=new Set();
    for(const m of managed){
        const k=canonical(m.osm),p=keyed.get(k);
        if(p||coordsOf(m)){
            const loc={...p,...m,managed:m,osm:m.osm||p?.osm};
            if(p) {loc.lat=p.lat;loc.lon=p.lon;loc.distance_m=p.distance_m;}
            if(loc.distance_m<=radius())results.push(loc);
            if(k)matched.add(k);
        } else if(directoryVisible){
            results.push({...m,managed:m,distance_m:null});
        }
    }
    for(const [k,p] of keyed){if(!matched.has(k))results.push(p);}
    return results;
}
function renderExplore(){
    const results=$("results");results.replaceChildren();parkingLayer.clearLayers();pins.clear();
    if(searchMatches.length){
        results.append(eNode("p",explorerT("Choose your destination","இடத்தை தேர்வு செய்யவும்")));
        for(const p of searchMatches){
            const c=eNode("article",null,"explorer-card");c.append(eNode("h3",p.name),eNode("p",p.address),eButton(explorerT("Find nearby parking","அருகில் parking தேட"),()=>selectOrigin(p)));results.append(c);
        }
        return;
    }
    let rows=mergeResults().filter(p=>{
        const source=$("explorerSource").value;
        if(savedOnly&&!favorites.has(keyOf(p)))return false;
        if(source==="managed"&&!p.managed || source==="mapped"&&p.managed)return false;
        if(vehicleFilter()&&p.managed&&!availableSlots(p).length)return false;
        if(vehicleFilter()&&!p.managed&&!$("includeUnknown").checked)return false;
        return true;
    });
    const sort=$("explorerSort").value;
    rows.sort((a,b)=>{
        const dist=(a.distance_m??Infinity)-(b.distance_m??Infinity);
        if(sort==="recommended"){
            const score=p=>p.managed&&availableSlots(p).length?0:p.managed?2:1;
            return score(a)-score(b)||dist||0;
        }
        if(sort==="price")return (a.managed?.hourly_rate??Infinity)-(b.managed?.hourly_rate??Infinity)||dist||0;
        return dist||0;
    });
    $("explorerCount").textContent=rows.length;
    if(!rows.length)results.append(eNode("div",explorerT("No matching parking found. Try a larger radius or change filters.","Parking கிடைக்கவில்லை. Radius அல்லது filter மாற்றவும்."),"explorer-empty"));
    for(const p of rows){
        results.append(parkingCard(p));
        if(map&&coordsOf(p)){
            const pin=L.circleMarker([Number(p.lat),Number(p.lon)],{color:"#fff",fillColor:p.managed?"#16a779":"#3888df",fillOpacity:.95,weight:2,radius:p.managed?9:7}).addTo(parkingLayer);
            pin.bindTooltip(eNode("span",p.name));pin.on("click",()=>selectParking(p,false));pins.set(keyOf(p),pin);
        }
    }
}
async function discover(){
    if(!searchOrigin)return;
    const token=++discoveryVersion, center=searchOrigin, rad=radius();
    inventory=[];managed=[];renderExplore();
    $("near").disabled=true;status(explorerT("Searching nearby parking…","அருகில் parking தேடுகிறது…"));
    const qs="lat="+encodeURIComponent(center.lat)+"&lon="+encodeURIComponent(center.lon)+"&radius="+rad;
    let localOK=false, liveOK=false, failures=0;
    const add=rows=>{const merged=new Map(inventory.map(p=>[canonical(p.osm),p]));for(const p of rows){const k=canonical(p.osm);if(k)merged.set(k,{...merged.get(k),...p});}inventory=[...merged.values()];};
    await Promise.all([
        api("/api/explorer/inventory?"+qs).then(data=>{
            if(token!==discoveryVersion)return;localOK=true;managed=data.managed||[];add(data.mapped||[]);renderExplore();
        }).catch(()=>{failures++;}),
        api("/api/parking?"+qs).then(data=>{
            if(token!==discoveryVersion)return;liveOK=true;add(data);renderExplore();
        }).catch(()=>{failures++;})
    ]);
    if(token!==discoveryVersion)return;
    $("near").disabled=false;
    status(failures? (localOK||liveOK?explorerT("Partial results. One data source is unavailable; retry if needed.","ஒரு data source கிடைக்கவில்லை; மீண்டும் முயற்சிக்கவும்."):explorerT("Parking lookup unavailable. Retry discovery.","Parking தேடல் கிடைக்கவில்லை.")):explorerT("Parking results updated. Mapped availability is not verified.","Parking results update ஆனது. Map availability உறுதி இல்லை."));
}
$("search").onsubmit=async event=>{
    event.preventDefault();const q=$("q").value.trim();if(!q)return;
    const token=++discoveryVersion;const btn=event.target.querySelector("button");btn.disabled=true;
    status(explorerT("Searching locations…","இடங்களை தேடுகிறது…"));
    try{
        const data=await api("/api/locations?q="+encodeURIComponent(q));
        if(token!==discoveryVersion)return;
        if(!data.length){status(explorerT("No destination found.","இடம் கிடைக்கவில்லை."));return;}
        selectOrigin(data[0]);
        // Alternatives remain explicitly accessible, without silently changing the search center.
        const opts=$("explorerAlternatives");opts.replaceChildren();
        for(const p of data){const o=eNode("option",p.address||p.name);o.value=String(opts.options.length);opts.append(o);}
        opts.hidden=data.length<2;opts.onchange=()=>selectOrigin(data[Number(opts.value)]);
    }catch(e){if(token===discoveryVersion)status(e.message);}finally{btn.disabled=false;}
};
$("pin").onclick=()=>{pin=true;status(explorerT("Tap a point on the map.","Map-ல் இடத்தை தேர்வு செய்யவும்."));};
map?.on("click",event=>{if(!pin)return;pin=false;selectOrigin({name:explorerT("Selected map point","தேர்வு செய்த இடம்"),lat:event.latlng.lat,lon:event.latlng.lng});});
$("gps").onclick=()=>{
    if(!navigator.geolocation)return status(explorerT("Location unavailable.","Location கிடைக்கவில்லை."));
    status(explorerT("Detecting location…","Location தேடுகிறது…"));
    navigator.geolocation.getCurrentPosition(pos=>{
        const {latitude:lat,longitude:lon,accuracy}=pos.coords;
        if(accuracy>500)return status(explorerT("Location is too approximate. Select a map point or search.","Location துல்லியமாக இல்லை; search செய்யவும்."));
        if(accuracyCircle)accuracyCircle.remove();
        if(map)accuracyCircle=L.circle([lat,lon],{radius:accuracy,color:"#22d3ee",fillOpacity:.1}).addTo(map);
        selectOrigin({name:explorerT("Device location","Device location"),lat,lon});
    },()=>status(explorerT("Location permission unavailable. Search instead.","Location permission இல்லை; search செய்யவும்.")),{enableHighAccuracy:true,maximumAge:0,timeout:20000});
};
$("near").onclick=discover;
$("explorerRadius").onchange=()=>{if(searchOrigin)discover();};
for(const id of ["explorerVehicle","explorerSource","explorerSort","includeUnknown"])$(id).onchange=renderExplore;
$("explorerFavorites").onclick=()=>{savedOnly=!savedOnly;$("explorerFavorites").setAttribute("aria-pressed",String(savedOnly));renderExplore();};
$("explorerDirectory").onclick=()=>{directoryVisible=!directoryVisible;$("explorerDirectory").setAttribute("aria-pressed",String(directoryVisible));renderExplore();};

if(!map){$("pin").disabled=true;$("map").classList.add("explorer-map-unavailable");$("map").textContent=explorerT("Map unavailable. Search still works.","Map கிடைக்கவில்லை. Search செய்யலாம்.");}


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

let sessionMode="active";
let sessionRefreshRunning=false;
function summarySessions(rows){
    $("sessionActive").textContent=rows.filter(r=>r.status==="active").length;
    $("sessionCompleted").textContent=rows.filter(r=>r.status!=="active"&&r.finish!=null).length;
    $("sessionTotal").textContent="₹"+rows.filter(r=>r.finish!=null).reduce((total,r)=>total+(Number(r.amount)||0),0).toFixed(2);
}
function updateSessionsView(){
    const holder=$("records");
    holder.querySelector(".session-empty")?.remove();
    const cards=[...holder.querySelectorAll(".record[data-session-status]")];
    let count=0;
    for(const card of cards){card.hidden=sessionMode==="active"&&card.dataset.sessionStatus!=="active";if(!card.hidden)count++;}
    if(!count){
        const empty=eNode("div",null,"session-empty");
        empty.append(eNode("h3",sessionMode==="active"?explorerT("No active parking sessions","Active parking session இல்லை"):explorerT("No parking sessions yet","Parking session இல்லை")),
            eNode("p",explorerT("Reserve a managed slot. Your session appears after an administrator verifies entry.","Managed slot பதிவு செய்யவும். Admin entry verify செய்ததும் session வரும்.")));
        const actions=eNode("div",null,"session-actions");
        actions.append(eLink(explorerT("Find parking","Parking தேட"),"#explore"),eLink(explorerT("My Bookings","என் bookings"),"/bookings"));
        empty.append(actions);holder.append(empty);
    }
}
for(const [id,mode] of [["sessionShowActive","active"],["sessionShowAll","all"]]){
    $(id).onclick=()=>{sessionMode=mode;$("sessionShowActive").setAttribute("aria-pressed",String(mode==="active"));$("sessionShowAll").setAttribute("aria-pressed",String(mode==="all"));updateSessionsView();};
}
$("sessionReload").onclick=()=>refresh();
setInterval(()=>{if(!document.hidden&&!$("sessions").hidden)refresh();},30000);
window.addEventListener("hashchange",()=>{if(location.hash==="#sessions")refresh();});
function enhanceSessionCard(element,record){
    element.dataset.sessionStatus=record.status;
    const info=eNode("div",null,"session-meta");
    info.append(eNode("p",record.booking_id!=null?explorerT("Managed QR session","Managed QR session"):explorerT("Personal external tracking","Personal parking பதிவு")));
    info.append(eNode("p",explorerT("Hourly rate","மணி கட்டணம்")+": ₹"+record.rate+"/hr"));
    if(record.booking_reference)info.append(eNode("p","Booking: "+record.booking_reference));
    if(record.slot_label)info.append(eNode("p","Slot: "+record.slot_label+(record.slot_floor?" · "+record.slot_floor:"")));
    if(record.booking_duration)info.append(eNode("p",explorerT("Reserved duration","முன்பதிவு நேரம்")+": "+record.booking_duration+"h"));
    element.append(info);
    if(record.booking_id!=null&&record.booking_reference){
        element.append(eLink(explorerT("View QR ticket","QR ticket பார்க்க"),"/bookings/"+encodeURIComponent(record.booking_id)+"/ticket"));
    }
}


async function refresh() {
    if(sessionRefreshRunning)return;
    sessionRefreshRunning=true;
    try {

        const rows = await api("/api/explorer/sessions");
        summarySessions(rows);
renderAnalytics(rows);
loadHistory(rows);
        $("records").replaceChildren();

        // Empty session state

        if (rows.length === 0) {

            updateSessionsView();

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
            enhanceSessionCard(element,record);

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

        updateSessionsView();
        tick();

    } catch (error) {
        $("records").textContent = error.message;
    } finally { sessionRefreshRunning=false; }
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

    sessions: "My Parking Sessions",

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

