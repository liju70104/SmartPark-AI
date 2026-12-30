import sqlite3
import math
import requests

from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DB = Path(__file__).with_name("smartpark_v3.db")

OVERPASS_URL = (
    "https://overpass-api.de/api/interpreter"
)


# ==========================================
# TAMIL NADU PARKING QUERY
# ==========================================

QUERY = """
[out:json][timeout:180];

area
    ["ISO3166-2"="IN-TN"]
    ["boundary"="administrative"]
    ->.tamilnadu;

nwr
    ["amenity"~"^(parking|motorcycle_parking|bicycle_parking)$"]
    (area.tamilnadu);

out center;
"""


# ==========================================
# DOWNLOAD OSM DATA
# ==========================================

print("=" * 55)
print(" SMARTPARK - TAMIL NADU PARKING DATA IMPORT")
print("=" * 55)

print("Connecting to OpenStreetMap...")
print("Downloading mapped parking locations...")
print("Please wait. This may take a few minutes.")


try:

    response = requests.post(

        OVERPASS_URL,

        data={"data": QUERY},

        headers={

            "User-Agent":
                "SmartPark-Educational-Prototype/1.0"

        },

        timeout=(15, 210)

    )

    response.raise_for_status()

    data = response.json()

except (requests.RequestException, ValueError) as error:

    print("IMPORT FAILED:", error)

    print("Existing database records were not changed.")

    raise SystemExit(1)


if data.get("remark"):

    print("Overpass returned a warning or partial result.")

    print("Import stopped to protect existing records.")

    raise SystemExit(1)


elements = data.get("elements", [])

if not elements:

    print("No parking data received.")

    raise SystemExit(1)


# ==========================================
# PROCESS REAL PARKING RECORDS
# ==========================================

records = []

skipped = 0

imported_at = datetime.now(
    timezone.utc
).isoformat()

source_updated = data.get(

    "osm3s", {}

).get("timestamp_osm_base")


for item in elements:

    tags = item.get("tags", {})

    osm_type = item.get("type")

    osm_id = item.get("id")

    if osm_type not in (
        "node", "way", "relation"
    ):

        skipped += 1

        continue


    # REAL COORDINATES

    center = item.get("center", {})

    latitude = item.get(
        "lat", center.get("lat")
    )

    longitude = item.get(
        "lon", center.get("lon")
    )

    if (

        not isinstance(latitude, (int, float))

        or not isinstance(longitude, (int, float))

        or not math.isfinite(latitude)

        or not math.isfinite(longitude)

        or not -90 <= latitude <= 90

        or not -180 <= longitude <= 180

    ):

        skipped += 1

        continue


    # MAPPED NAME

    name = (

        tags.get("name:en")

        or tags.get("name")

        or tags.get("name:ta")

    )


    # MAPPED ADDRESS INFORMATION

    address_parts = [

        tags.get("addr:housenumber"),

        tags.get("addr:street"),

        tags.get("addr:suburb"),

        tags.get("addr:city") or tags.get("addr:town"),

        tags.get("addr:district"),

        tags.get("addr:state"),

        tags.get("addr:postcode")

    ]

    address = ", ".join(

        part for part in address_parts

        if part

    ) or None


    # PARKING ATTRIBUTES

    category = tags.get("amenity")

    parking_type = tags.get("parking")

    capacity = tags.get("capacity")

    fee = tags.get("fee")

    access = tags.get("access")

    operator = tags.get("operator")

    opening_hours = tags.get("opening_hours")


    # SOURCE URL

    osm_url = (

        f"https://www.openstreetmap.org/"

        f"{osm_type}/{osm_id}"

    )


    records.append((

        osm_type,

        osm_id,

        name,

        address,

        latitude,

        longitude,

        category,

        parking_type,

        capacity,

        fee,

        access,

        operator,

        opening_hours,

        osm_url,

        imported_at,

        source_updated

    ))


if not records:

    print("No usable coordinates were received.")

    raise SystemExit(1)


# ==========================================
# SAVE DATABASE
# ==========================================

connection = sqlite3.connect(DB)

try:

    with connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS mapped_parking_catalog (

                osm_type TEXT NOT NULL,

                osm_id INTEGER NOT NULL,

                name TEXT,

                address TEXT,

                latitude REAL NOT NULL,

                longitude REAL NOT NULL,

                category TEXT,

                parking_type TEXT,

                capacity TEXT,

                fee TEXT,

                access TEXT,

                operator TEXT,

                opening_hours TEXT,

                osm_url TEXT NOT NULL,

                imported_at TEXT NOT NULL,

                source_updated TEXT,

                PRIMARY KEY(osm_type, osm_id)

            )
        """)

        connection.executemany("""
            INSERT INTO mapped_parking_catalog (

                osm_type,

                osm_id,

                name,

                address,

                latitude,

                longitude,

                category,

                parking_type,

                capacity,

                fee,

                access,

                operator,

                opening_hours,

                osm_url,

                imported_at,

                source_updated

            )

            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?
            )

            ON CONFLICT(osm_type, osm_id)

            DO UPDATE SET

                name = excluded.name,

                address = excluded.address,

                latitude = excluded.latitude,

                longitude = excluded.longitude,

                category = excluded.category,

                parking_type = excluded.parking_type,

                capacity = excluded.capacity,

                fee = excluded.fee,

                access = excluded.access,

                operator = excluded.operator,

                opening_hours = excluded.opening_hours,

                osm_url = excluded.osm_url,

                imported_at = excluded.imported_at,

                source_updated = excluded.source_updated

        """, records)

        total = connection.execute("""
            SELECT COUNT(*)
            FROM mapped_parking_catalog
        """).fetchone()[0]

finally:

    connection.close()


# ==========================================
# IMPORT SUMMARY
# ==========================================

print()
print("=" * 55)

print(" TAMIL NADU PARKING IMPORT COMPLETED")

print("=" * 55)

print("Records received:", len(elements))

print("Records imported or updated:", len(records))

print("Skipped records:", skipped)

print("Database catalogue total:", total)

print("Source:", "OpenStreetMap contributors")

print("Source update:", source_updated)

print("Imported at:", imported_at)

print("Database:", DB.name)

print("Live operator availability: Unavailable")

print("=" * 55)