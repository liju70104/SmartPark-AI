"""Optionally copy only public mapped parking records to a new cloud database.
No users, OTPs, sessions, invoices, vehicles, bookings, or managed slots copied.
Run locally only after reviewing mapped_parking_catalog for private information.
"""
import argparse
import os
import sqlite3
from pathlib import Path
from dotenv import load_dotenv

FIELDS = (
    "osm_type", "osm_id", "name", "address", "latitude", "longitude",
    "category", "parking_type", "capacity", "fee", "access", "operator",
    "opening_hours", "osm_url", "imported_at", "source_updated", "district",
    "district_source",
)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default="smartpark_v3.db")
    parser.add_argument("--confirm-public-catalogue", action="store_true")
    options = parser.parse_args()
    if not options.confirm_public_catalogue:
        parser.error("Review the catalogue first, then explicitly confirm it is public data.")
    load_dotenv()
    if not os.getenv("DATABASE_URL"):
        raise SystemExit("DATABASE_URL is not configured; no changes made.")
    with sqlite3.connect(Path(options.source).resolve().as_uri() + "?mode=ro", uri=True) as source:
        available = {r[1] for r in source.execute("PRAGMA table_info(mapped_parking_catalog)")}
        if not {"osm_type", "osm_id", "latitude", "longitude", "osm_url", "imported_at"} <= available:
            raise SystemExit("Source catalogue schema incomplete; no changes made.")
        projection = ", ".join(name if name in available else "NULL" for name in FIELDS)
        records = source.execute("SELECT " + projection + " FROM mapped_parking_catalog").fetchall()
    from app import db
    sql = (
        "INSERT INTO mapped_parking_catalog (" + ", ".join(FIELDS) + ") "
        "VALUES (" + ", ".join("?" for _ in FIELDS) + ") "
        "ON CONFLICT (osm_type, osm_id) DO NOTHING"
    )
    with db() as c:
        for record in records:
            c.execute(sql, record)
    print(f"Processed {len(records)} public catalogue entries; existing entries preserved.")

if __name__ == "__main__":
    main()
