
# ==============================================
# SMARTPARK - COMPLETE BACKEND
# ==============================================

import os
import re
import sqlite3
import time
import math
import io
import threading
import uuid

from datetime import datetime, timezone, timedelta
from pathlib import Path
from contextlib import contextmanager
from database import connect_database, prepare_postgres
from xml.sax.saxutils import escape

from flask import (
    g,
    Flask,
    request,
    jsonify,
    render_template,
    send_file
)

import requests
from dotenv import load_dotenv

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

import razorpay


# ==============================================
# APPLICATION CONFIGURATION
# ==============================================

load_dotenv()

app = Flask(__name__)

DB = Path(__file__).with_name("smartpark_v3.db")

lock = threading.Lock()

cache = {}

last = 0


# ==============================================
# DATABASE CONNECTION
# FIX: AUTOMATIC CONNECTION CLOSING
# ==============================================

@contextmanager
def db():
    with connect_database(DB) as connection:
        yield connection


# ==============================================
# DATABASE INITIALIZATION AND MIGRATION
# ==============================================

def init_db():

    with db() as c:

        c.execute("""
            CREATE TABLE IF NOT EXISTS sessions (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                place TEXT NOT NULL,

                address TEXT,

                vehicle TEXT NOT NULL,

                vehicle_type TEXT DEFAULT 'Unspecified',

                rate INTEGER NOT NULL,

                start INTEGER NOT NULL,

                finish INTEGER,

                amount INTEGER,

                status TEXT DEFAULT 'active',

                order_id TEXT,

                payment_id TEXT,

                osm_url TEXT

            )
        """)

        columns = {

            row["name"]

            for row in c.execute(
                "PRAGMA table_info(sessions)"
            )

        }

        # Preserve older database records

        if "vehicle_type" not in columns:

            c.execute("""
                ALTER TABLE sessions
                ADD COLUMN vehicle_type
                TEXT DEFAULT 'Unspecified'
            """)

        if "osm_url" not in columns:

            c.execute("""
                ALTER TABLE sessions
                ADD COLUMN osm_url TEXT
            """)

        if "order_id" not in columns:

            c.execute("""
                ALTER TABLE sessions
                ADD COLUMN order_id TEXT
            """)

        if "payment_id" not in columns:

            c.execute("""
                ALTER TABLE sessions
                ADD COLUMN payment_id TEXT
            """)


# Initialize database on import and direct execution

prepare_postgres(db)
init_db()


# ==============================================
# EXTERNAL MAP API REQUESTS
# ==============================================

def external(url, params, method="get"):

    global last

    key = str((url, params, method))

    with lock:

        if key in cache:

            cached_time, cached_data = cache[key]

            if time.time() - cached_time < 300:

                return cached_data

        wait_time = max(

            0,

            1.1 - (time.monotonic() - last)

        )

        time.sleep(wait_time)

        last = time.monotonic()

        response = requests.request(

            method,

            url,

            params=params if method == "get" else None,

            data=params if method == "post" else None,

            headers={

                "User-Agent":
                    "SmartParkStudentPrototype/3.1"

            },

            timeout=35

        )

        response.raise_for_status()

        data = response.json()

        if len(cache) >= 200:

            cache.pop(next(iter(cache)))

        cache[key] = (time.time(), data)

        return data


@app.errorhandler(requests.RequestException)
def upstream(error):

    return jsonify({

        "error":
            "Map service temporarily unavailable. "
            "Please try again later."

    }), 503


# ==============================================
# HOME PAGE
# ==============================================

@app.route("/")
def home():

    return render_template("index.html")


# ==============================================
# INDIA-WIDE LOCATION SEARCH
# ==============================================

@app.get("/api/locations")
def locations():

    query = request.args.get(
        "q", ""
    ).strip()[:180]

    if not query:

        return jsonify([])

    data = external(

        "https://nominatim.openstreetmap.org/search",

        {

            "q": query,

            "format": "jsonv2",

            "countrycodes": "in",

            "addressdetails": 1,

            "limit": 8

        }

    )

    results = []

    for place in data:

        results.append({

            "name": (

                place.get("name")

                or place["display_name"].split(",")[0]

            ),

            "address": place["display_name"],

            "lat": float(place["lat"]),

            "lon": float(place["lon"])

        })

    return jsonify(results)


# ==============================================
# REAL NEARBY PARKING DISCOVERY
# ==============================================

@app.get("/api/parking")
def parking():

    try:

        lat = float(request.args["lat"])

        lon = float(request.args["lon"])

        radius = int(request.args.get("radius", 2500))
        if radius not in (1000, 2500, 5000, 10000, 20000):
            raise ValueError()

        if not (6 <= lat <= 38 and 68 <= lon <= 98):

            raise ValueError()

    except (ValueError, KeyError, TypeError):

        return jsonify({

            "error": "Select a valid location in India"

        }), 400

    query = f"""
        [out:json][timeout:25];

        nwr["amenity"="parking"]
        (around:{radius},{lat},{lon});

        out center 100;
    """

    data = external(

        "https://overpass-api.de/api/interpreter",

        {"data": query},

        "post"

    )

    results = []

    for place in data.get("elements", []):

        tags = place.get("tags", {})

        position = place.get("center", place)

        if "lat" not in position or "lon" not in position:

            continue

        parking_lat = position["lat"]

        parking_lon = position["lon"]

        # Haversine straight-line distance

        dlat = math.radians(parking_lat - lat)

        dlon = math.radians(parking_lon - lon)

        a = (

            math.sin(dlat / 2) ** 2

            + math.cos(math.radians(lat))

            * math.cos(math.radians(parking_lat))

            * math.sin(dlon / 2) ** 2

        )

        distance = 6371 * 2 * math.asin(

            math.sqrt(min(1, a))

        )

        address = ", ".join(

            tags[key]

            for key in [

                "addr:street",

                "addr:suburb",

                "addr:city",

                "addr:postcode"

            ]

            if key in tags

        )

        results.append({

            "name": tags.get("name")
                    or "Unnamed mapped parking",

            "address": address
                       or "Address not mapped",

            "lat": parking_lat,

            "lon": parking_lon,

            "distance_m": round(distance * 1000),

            "capacity": tags.get("capacity"),

            "access": tags.get("access"),

            "fee": tags.get("fee"),

            "osm": (

                "https://www.openstreetmap.org/"

                f"{place['type']}/{place['id']}"

            ),

            "availability": None

        })

    results.sort(

        key=lambda item: item["distance_m"]

    )

    return jsonify(results)


# ==============================================
# REVERSE GEOCODING
# ==============================================

@app.get("/api/reverse-location")
def reverse_location():

    try:

        lat = float(request.args["lat"])

        lon = float(request.args["lon"])

        if not (6 <= lat <= 38 and 68 <= lon <= 98):

            raise ValueError()

    except (ValueError, KeyError, TypeError):

        return jsonify({

            "error": "Invalid coordinates"

        }), 400

    data = external(

        "https://nominatim.openstreetmap.org/reverse",

        {

            "lat": round(lat, 6),

            "lon": round(lon, 6),

            "format": "jsonv2",

            "addressdetails": 1,

            "zoom": 18

        }

    )

    if data.get("error"):

        return jsonify({

            "error": "Nearby address not available"

        }), 404

    address = data.get("address", {})

    return jsonify({

        "display_name": data.get(

            "display_name",

            "Address unavailable"

        ),

        "road": address.get("road"),

        "area": (

            address.get("suburb")

            or address.get("neighbourhood")

            or address.get("locality")

        ),

        "city": (

            address.get("city")

            or address.get("town")

            or address.get("village")

        ),

        "district": (

            address.get("state_district")

            or address.get("county")

        ),

        "state": address.get("state"),

        "pincode": address.get("postcode"),

        "country": address.get("country"),

        "latitude": lat,

        "longitude": lon,

        "source": "OpenStreetMap / Nominatim"

    })


# ==============================================
# VEHICLE REGISTRATION AND SESSION MANAGEMENT
# ==============================================

@app.route(
    "/api/sessions",
    methods=["GET", "POST"]
)
def sessions():

    with db() as c:

        if request.method == "GET":

            records = (
                c.execute(
                    "SELECT * FROM sessions ORDER BY id DESC"
                ).fetchall()
                if g.user["role"] == "admin"
                else c.execute(
                    "SELECT * FROM sessions WHERE user_id=? ORDER BY id DESC",
                    (g.user["id"],)
                ).fetchall()
            )

            return jsonify([

                dict(record)

                for record in records

            ])

        data = request.get_json(silent=True) or {}

        if not isinstance(data, dict):

            return jsonify(error="Invalid request"), 400

        try:

            vehicle = re.sub(

                r"[ -]",

                "",

                str(data["vehicle"]).strip().upper()

            )

            vehicle_type = data["vehicle_type"]

            place = str(data["place"]).strip()

            address = str(data.get("address", ""))

            osm_url = str(data.get("osm", ""))

            rate = int(data["rate"])

            # Vehicle validation

            if not re.fullmatch(

                r"[A-Z0-9]{5,15}", vehicle

            ):

                raise ValueError(

                    "Invalid vehicle number format"

                )

            if not any(ch.isdigit() for ch in vehicle):

                raise ValueError(

                    "Vehicle number must contain digits"

                )

            if vehicle_type not in [

                "Car", "Bike", "SUV", "Other"

            ]:

                raise ValueError(

                    "Select a valid vehicle type"

                )

            if not 0 < rate <= 100000:

                raise ValueError(

                    "Enter a valid hourly parking rate"

                )

            if not place or not osm_url.startswith(

                "https://www.openstreetmap.org/"

            ):

                raise ValueError(

                    "Select a mapped parking facility"

                )

            if data.get("authorized") is not True:

                raise ValueError(

                    "Confirm local session authorization"

                )

        except (ValueError, KeyError, TypeError) as error:

            return jsonify({

                "error": str(error)

            }), 400

        c.execute("BEGIN IMMEDIATE")

        existing = c.execute("""

            SELECT id FROM sessions

            WHERE REPLACE(

                REPLACE(UPPER(vehicle), ' ', ''),

                '-', ''

            ) = ?

            AND status = 'active'

        """, (vehicle,)).fetchone()

        if existing:

            return jsonify({

                "error":

                    "This vehicle already has an active session"

            }), 409

        c.execute("""

            INSERT INTO sessions (

                place,

                address,

                vehicle,

                vehicle_type,

                rate,

                start,

                status,

                osm_url, user_id

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            place,

            address,

            vehicle,

            vehicle_type,

            rate,

            int(time.time()),

            "active",

            osm_url, g.user["id"]

        ))

    return jsonify({

        "ok": True,

        "message": "Local parking session started"

    })


# ==============================================
# AUTOMATIC PARKING BILL GENERATION
# ==============================================

@app.post("/api/sessions/<int:i>/bill")
def bill(i):

    with db() as c:

        c.execute("BEGIN IMMEDIATE")

        record = c.execute("""

            SELECT * FROM sessions

            WHERE id = ?

        """, (i,)).fetchone()

        if not record:

            return jsonify({

                "error": "Session not found"

            }), 404

        if record["status"] == "active":

            now = int(time.time())

            seconds = max(

                0,

                now - record["start"]

            )

            hours = max(

                1,

                math.ceil(seconds / 3600)

            )

            amount = hours * record["rate"]

            c.execute("""

                UPDATE sessions

                SET finish = ?,

                    amount = ?,

                    status = 'unpaid'

                WHERE id = ?

            """, (

                now,

                amount,

                i

            ))

    return jsonify({

        "ok": True,

        "message": "Parking bill generated"

    })


# ==============================================
# DIGITAL PAYMENT SIMULATION
# FIX: RESTORED MISSING PAYMENT API
# ==============================================

@app.post("/api/sessions/<int:i>/simulate-payment")
def simulate_payment(i):

    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):

        return jsonify(error="Invalid request"), 400

    method = data.get("method")

    if method not in ["UPI", "Card"]:

        return jsonify({

            "error": "Invalid payment method"

        }), 400

    with db() as c:

        c.execute("BEGIN IMMEDIATE")

        record = c.execute("""

            SELECT * FROM sessions

            WHERE id = ?

        """, (i,)).fetchone()

        if not record:

            return jsonify({

                "error": "Parking session not found"

            }), 404

        if record["status"] != "unpaid":

            return jsonify({

                "error":

                    "Only unpaid bills can be processed"

            }), 409

        payment_reference = (

            "SIM-"

            + method.upper()

            + "-"

            + uuid.uuid4().hex[:12].upper()

        )

        c.execute("""

            UPDATE sessions

            SET status = 'simulated',

                payment_id = ?

            WHERE id = ?

        """, (

            payment_reference,

            i

        ))

    return jsonify({

        "success": True,

        "message": "Payment simulation successful",

        "method": method,

        "amount": record["amount"],

        "reference": payment_reference,

        "real_money_transferred": False

    })


# ==============================================
# OPTIONAL AUTHORIZED RAZORPAY TEST GATEWAY
# ==============================================

def gateway():

    key = os.getenv("RAZORPAY_KEY_ID", "")

    secret = os.getenv("RAZORPAY_KEY_SECRET", "")

    if key.startswith("rzp_test_") and secret:

        return key, razorpay.Client(

            auth=(key, secret)

        )

    return None, None


@app.post("/api/sessions/<int:i>/order")
def order(i):

    key, client = gateway()

    if not client:

        return jsonify({

            "error":

                "Authorized test gateway not configured"

        }), 503

    with db() as c:

        c.execute("BEGIN IMMEDIATE")

        record = c.execute(

            "SELECT * FROM sessions WHERE id = ?",

            (i,)

        ).fetchone()

        if not record or record["status"] != "unpaid":

            return jsonify({

                "error": "Generate unpaid bill first"

            }), 400

        try:

            if record["order_id"]:

                result = client.order.fetch(

                    record["order_id"]

                )

            else:

                result = client.order.create({

                    "amount": record["amount"] * 100,

                    "currency": "INR",

                    "receipt": f"smartpark-{i}"

                })

            c.execute("""

                UPDATE sessions

                SET order_id = ?

                WHERE id = ?

            """, (result["id"], i))

        except Exception:

            return jsonify({

                "error": "Test gateway unavailable"

            }), 503

    return jsonify({

        "key": key,

        "order_id": result["id"],

        "amount": result["amount"]

    })


@app.post("/api/sessions/<int:i>/verify")
def verify(i):

    _, client = gateway()

    if not client:

        return jsonify({

            "error": "Test gateway unavailable"

        }), 503

    data = request.get_json(silent=True) or {}

    with db() as c:

        c.execute("BEGIN IMMEDIATE")

        record = c.execute(

            "SELECT * FROM sessions WHERE id = ?",

            (i,)

        ).fetchone()

        try:

            if (

                not record

                or record["status"] != "unpaid"

                or data["razorpay_order_id"]
                   != record["order_id"]

            ):

                raise ValueError()

            client.utility.verify_payment_signature(data)

            payment = client.payment.fetch(

                data["razorpay_payment_id"]

            )

            if (

                payment["status"] != "captured"

                or payment["amount"] != record["amount"] * 100

                or payment["currency"] != "INR"

                or payment["order_id"] != record["order_id"]

            ):

                raise ValueError()

        except Exception:

            return jsonify({

                "error": "Test payment not verified"

            }), 400

        c.execute("""

            UPDATE sessions

            SET status = 'paid',

                payment_id = ?

            WHERE id = ?

        """, (payment["id"], i))

    return jsonify(ok=True)


# ==============================================
# PROFESSIONAL PDF INVOICE GENERATION
# ==============================================

@app.get("/api/sessions/<int:i>/pdf")
def pdf(i):

    with db() as c:

        record = c.execute("""

            SELECT * FROM sessions

            WHERE id = ?

        """, (i,)).fetchone()

    if not record:

        return jsonify({

            "error": "Parking session not found"

        }), 404

    if record["status"] == "active":

        return jsonify({

            "error": "Generate the parking bill first"

        }), 400

    IST = timezone(

        timedelta(hours=5, minutes=30)

    )

    entry = datetime.fromtimestamp(

        record["start"], IST

    )

    exit_time = datetime.fromtimestamp(

        record["finish"], IST

    )

    seconds = max(

        0,

        record["finish"] - record["start"]

    )

    duration = (

        f"{seconds // 3600}h "

        f"{(seconds % 3600) // 60}m "

        f"{seconds % 60}s"

    )

    billable_hours = max(

        1,

        math.ceil(seconds / 3600)

    )

    invoice_number = f"SP-{i:06d}"

    vehicle_type = (

        record["vehicle_type"]

        or "Unspecified"

    )

    if record["status"] == "simulated":

        payment_status = (

            "SIMULATED - NO MONEY TRANSFERRED"

        )

        status_color = "#0891B2"

    elif record["status"] == "paid":

        payment_status = "TEST PAYMENT COMPLETED"

        status_color = "#059669"

    else:

        payment_status = record["status"].upper()

        status_color = "#D97706"

    payment_reference = (

        record["payment_id"]

        or "Not available"

    )

    # Create single-page-oriented A4 invoice

    buffer = io.BytesIO()

    document = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        rightMargin=35,

        leftMargin=35,

        topMargin=30,

        bottomMargin=30,

        title=f"SmartPark Invoice {invoice_number}",

        author="SmartPark"

    )

    elements = []

    styles = getSampleStyleSheet()

    navy = colors.HexColor("#0C2438")

    green = colors.HexColor("#059669")

    light = colors.HexColor("#F1F5F9")

    border = colors.HexColor("#CBD5E1")

    width = document.width - 12

    # PDF styles

    styles.add(ParagraphStyle(

        name="InvoiceText",

        fontName="Helvetica",

        fontSize=10,

        leading=13,

        textColor=colors.HexColor("#334155")

    ))

    styles.add(ParagraphStyle(

        name="InvoiceHeading",

        fontName="Helvetica-Bold",

        fontSize=13,

        leading=16,

        spaceAfter=7,

        textColor=navy

    ))

    styles.add(ParagraphStyle(

        name="InvoiceFooter",

        fontName="Helvetica",

        fontSize=8,

        leading=11,

        alignment=TA_CENTER,

        textColor=colors.HexColor("#64748B")

    ))

    styles.add(ParagraphStyle(

        name="BrandHeader",

        fontName="Helvetica-Bold",

        fontSize=25,

        leading=30,

        textColor=colors.white

    ))

    def safe(value):

        text = (

            "Unavailable"

            if value is None or value == ""

            else str(value)

        )

        return Paragraph(

            escape(text),

            styles["InvoiceText"]

        )

    def create_table(data):

        table = Table(

            data,

            colWidths=[

                width * 0.34,

                width * 0.66

            ]

        )

        table.setStyle(TableStyle([

            ("BACKGROUND", (0, 0), (0, -1), light),

            ("GRID", (0, 0), (-1, -1), 0.5, border),

            ("FONTNAME", (0, 0), (0, -1),

             "Helvetica-Bold"),

            ("FONTSIZE", (0, 0), (-1, -1), 10),

            ("TEXTCOLOR", (0, 0), (-1, -1), navy),

            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            ("LEFTPADDING", (0, 0), (-1, -1), 10),

            ("RIGHTPADDING", (0, 0), (-1, -1), 10),

            ("TOPPADDING", (0, 0), (-1, -1), 7),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)

        ]))

        return table

    # Premium PDF header

    header = Table([[

        Paragraph(

            "SmartPark"

            '<br/>'

            '<font size="9" color="#94C9DC">'

            'INTELLIGENT PARKING MANAGEMENT'

            '</font>',

            styles["BrandHeader"]

        )

    ]], colWidths=[width])

    header.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, -1), navy),

        ("LEFTPADDING", (0, 0), (-1, -1), 18),

        ("TOPPADDING", (0, 0), (-1, -1), 12),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 12)

    ]))

    elements.append(header)

    elements.append(Spacer(1, 14))

    # Invoice information

    invoice_info = Table([

        [

            Paragraph(

                "<b>PARKING INVOICE</b>",

                styles["Heading2"]

            ),

            Paragraph(

                f'<font color="{status_color}">'

                f'<b>{payment_status}</b></font>',

                styles["InvoiceText"]

            )

        ],

        [

            safe(f"Invoice No: {invoice_number}"),

            safe(f"Date: {exit_time:%d-%m-%Y}")

        ]

    ], colWidths=[width * 0.48, width * 0.52])

    invoice_info.setStyle(TableStyle([

        ("VALIGN", (0, 0), (-1, -1), "TOP"),

        ("TOPPADDING", (0, 0), (-1, -1), 4),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 4)

    ]))

    elements.append(invoice_info)

    elements.append(Spacer(1, 12))

    # Parking and vehicle details

    elements.append(Paragraph(

        "Parking &amp; Vehicle Details",

        styles["InvoiceHeading"]

    ))

    elements.append(create_table([

        ["Session ID", safe(i)],

        ["Parking Location", safe(record["place"])],

        ["Parking Address", safe(record["address"])],

        ["Vehicle Number", safe(record["vehicle"])],

        ["Vehicle Type", safe(vehicle_type)]

    ]))

    elements.append(Spacer(1, 14))

    # Parking duration and charges

    elements.append(Paragraph(

        "Parking Duration &amp; Charges",

        styles["InvoiceHeading"]

    ))

    elements.append(create_table([

        [

            "Entry Time (IST)",

            safe(entry.strftime(

                "%d-%m-%Y %I:%M:%S %p"

            ))

        ],

        [

            "Exit Time (IST)",

            safe(exit_time.strftime(

                "%d-%m-%Y %I:%M:%S %p"

            ))

        ],

        ["Total Duration", safe(duration)],

        ["Billable Hours", safe(billable_hours)],

        [

            "Hourly Parking Rate",

            safe(f"INR {record['rate']:.2f}")

        ]

    ]))

    elements.append(Spacer(1, 14))

    # Total bill

    total_table = Table([[

        "TOTAL BILL",

        f"INR {record['amount']:.2f}"

    ]], colWidths=[width * 0.55, width * 0.45])

    total_table.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, -1),

         colors.HexColor("#ECFDF5")),

        ("TEXTCOLOR", (0, 0), (-1, -1), green),

        ("FONTNAME", (0, 0), (-1, -1),

         "Helvetica-Bold"),

        ("FONTSIZE", (0, 0), (-1, -1), 17),

        ("ALIGN", (1, 0), (1, 0), "RIGHT"),

        ("LEFTPADDING", (0, 0), (-1, -1), 12),

        ("RIGHTPADDING", (0, 0), (-1, -1), 12),

        ("TOPPADDING", (0, 0), (-1, -1), 12),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 12)

    ]))

    elements.append(total_table)

    elements.append(Spacer(1, 12))

    # Payment information

    elements.append(Paragraph(

        "Payment Information",

        styles["InvoiceHeading"]

    ))

    elements.append(create_table([

        ["Payment Status", safe(payment_status)],

        ["Payment Reference", safe(payment_reference)]

    ]))

    elements.append(Spacer(1, 14))

    # Footer

    elements.append(Paragraph(

        "<b>SmartPark | Department Mini Project</b>",

        styles["InvoiceFooter"]

    ))

    elements.append(Spacer(1, 4))

    elements.append(Paragraph(

        "Computer-generated prototype bill. "

        "Not an official parking operator invoice. "

        "Parking availability and tariffs are "

        "not independently verified. "

        "Simulated payments do not transfer money.",

        styles["InvoiceFooter"]

    ))

    document.build(elements)

    buffer.seek(0)

    return send_file(

        buffer,

        mimetype="application/pdf",

        as_attachment=True,

        download_name=f"{invoice_number}.pdf"

    )


# ==============================================
# APPLICATION START
# KEEP THIS BLOCK AT THE END
# ==============================================

from auth import install_auth
install_auth(app, db)

from admin_panel import install_admin
install_admin(app, db)

from parking_admin import install_parking_admin
install_parking_admin(app, db)

from parking_catalog import install_parking_catalog
install_parking_catalog(app, db)

from explorer_upgrade import install_explorer_upgrade
install_explorer_upgrade(app, db)

from booking import install_booking
install_booking(app, db)

from booking_qr import install_booking_qr
install_booking_qr(app, db)

from gate_control import install_gate_control
install_gate_control(app, db)

from booking_billing import install_booking_billing
install_booking_billing(app, db)

from vehicles import install_vehicles
install_vehicles(app, db)

from recommendation import install_recommendation
install_recommendation(app, db)

from demand_prediction import install_demand_prediction
install_demand_prediction(app, db)


from parking_layout import install_parking_layout

install_parking_layout(app, db)


from floor_admin import install_floor_admin

install_floor_admin(app, db)


from notifications import install_notifications

install_notifications(app, db)


from parking_assistant import install_parking_assistant

install_parking_assistant(app, db)


from advanced_analytics import install_advanced_analytics

install_advanced_analytics(app, db)


from analytics_export import install_analytics_export

install_analytics_export(app, db)

from booking_expiry import install_booking_expiry

install_booking_expiry(app, db)

from automation_admin import install_automation_admin

install_automation_admin(app, db)

from settings_page import install_settings_page

install_settings_page(app, db)

from password_reset import install_password_reset

install_password_reset(app, db)

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=False

    )
