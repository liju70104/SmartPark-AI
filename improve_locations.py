import sqlite3
import requests

from pathlib import Path

from shapely.geometry import Point, shape

from shapely.strtree import STRtree

from shapely import make_valid


# ==========================================
# CONFIGURATION
# ==========================================

DB = Path(__file__).with_name("smartpark_v3.db")

BOUNDARY_API = (
    "https://www.geoboundaries.org/"
    "api/current/gbOpen/IND/ADM2/"
)


print("Downloading district boundary metadata...")


try:

    response = requests.get(
        BOUNDARY_API,
        timeout=60
    )

    response.raise_for_status()

    metadata = response.json()

    download_url = metadata["gjDownloadURL"]

    boundary_year = metadata.get(
        "boundaryYearRepresented",
        metadata.get(
            "boundaryYear", "Unknown"
        )
    )

    print("Downloading district boundary data...")

    response = requests.get(

        download_url,

        timeout=180

    )

    response.raise_for_status()

    boundaries = response.json()

except (requests.RequestException, ValueError, KeyError) as error:

    raise SystemExit(
        f"Boundary download failed: {error}"
    )


# ==========================================
# PREPARE DISTRICT GEOMETRIES
# ==========================================

geometries = []

district_names = []


for feature in boundaries.get("features", []):

    properties = feature.get("properties", {})

    name = properties.get("shapeName")

    if not name or not feature.get("geometry"):

        continue

    geometry = shape(feature["geometry"])

    if not geometry.is_valid:

        geometry = make_valid(geometry)

    if geometry.is_empty:

        continue

    geometries.append(geometry)

    district_names.append(name)


if not geometries:

    raise SystemExit(
        "No usable district boundaries received."
    )


tree = STRtree(geometries)


# ==========================================
# UPDATE SQLITE DATABASE
# ==========================================

connection = sqlite3.connect(DB)

connection.row_factory = sqlite3.Row

matched = 0

unmatched = 0


try:

    with connection:

        columns = {

            row["name"]

            for row in connection.execute(
                "PRAGMA table_info(mapped_parking_catalog)"
            )

        }

        if "district" not in columns:

            connection.execute("""
                ALTER TABLE mapped_parking_catalog
                ADD COLUMN district TEXT
            """)

        if "district_source" not in columns:

            connection.execute("""
                ALTER TABLE mapped_parking_catalog
                ADD COLUMN district_source TEXT
            """)

        records = connection.execute("""
            SELECT

                osm_type,

                osm_id,

                latitude,

                longitude

            FROM mapped_parking_catalog

        """).fetchall()


        # MATCH PARKING COORDINATES

        for record in records:

            point = Point(

                record["longitude"],

                record["latitude"]

            )

            candidates = tree.query(point)

            matches = {

                district_names[int(index)]

                for index in candidates

                if geometries[int(index)].covers(point)

            }

            district = (

                next(iter(matches))

                if len(matches) == 1

                else None

            )

            if district:

                matched += 1

            else:

                unmatched += 1

            connection.execute("""
                UPDATE mapped_parking_catalog

                SET district = ?,

                    district_source = ?

                WHERE osm_type = ?

                AND osm_id = ?

            """, (

                district,

                f"geoBoundaries ADM2, year {boundary_year}"
                if district else None,

                record["osm_type"],

                record["osm_id"]

            ))

finally:

    connection.close()


print("=" * 45)

print("SmartPark Location Enrichment Completed")

print("=" * 45)

print("Districts matched:", matched)

print("Unmatched records:", unmatched)

print("Boundary reference year:", boundary_year)

print("Boundary source:", metadata.get("boundarySource"))

print("License:", metadata.get("boundaryLicense"))

print("=" * 45)